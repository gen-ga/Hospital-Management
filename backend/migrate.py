"""Stage the legacy data in prefixed tables and verify it without touching originals.

Run: python migrate.py stage
The separate promote command will be provided only after staged counts/FKs are reviewed.
"""
import hashlib
import os
import secrets
import sys
from pathlib import Path

import pymysql
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent
load_dotenv(ROOT / ".env")
TABLES = ["departments", "users", "doctors", "patients", "appointments", "operations", "rooms", "room_visits", "medicines", "prescriptions", "prescription_items", "reports", "sessions"]
SINGULAR = ["department", "doctor", "patient", "appointment", "operation", "medicine"]


def connect():
    return pymysql.connect(host=os.getenv("DB_HOST", "127.0.0.1"), port=int(os.getenv("DB_PORT", "3306")),
                           user=os.environ["DB_USER"], password=os.environ["DB_PASSWORD"],
                           database=os.environ["DB_NAME"], charset="utf8mb4", autocommit=False,
                           cursorclass=pymysql.cursors.DictCursor)


def pbkdf2(value: str) -> str:
    salt = secrets.token_bytes(16)
    rounds = 310_000
    digest = hashlib.pbkdf2_hmac("sha256", value.encode(), salt, rounds)
    return f"pbkdf2_sha256${rounds}${salt.hex()}${digest.hex()}"


def rows(cursor, sql, args=None):
    cursor.execute(sql, args or ())
    return cursor.fetchall()


def stage_ddl(cursor):
    raw = (ROOT / "sql" / "schema.sql").read_text(encoding="utf-8")
    statements, current = [], []
    for line in raw.splitlines():
        if line.lstrip().startswith("--"):
            continue
        current.append(line)
        if ";" in line:
            statements.append("\n".join(current).rsplit(";", 1)[0].strip())
            current = []
    staged = []
    for statement in statements:
        for name in TABLES:
            statement = statement.replace(f"CREATE TABLE {name} (", f"CREATE TABLE stage_{name} (")
            statement = statement.replace(f"REFERENCES {name} (", f"REFERENCES stage_{name} (")
        statement = statement.replace("CONSTRAINT fk_", "CONSTRAINT fk_stage_")
        staged.append(statement)
    for table in TABLES:
        if rows(cursor, "SHOW TABLES LIKE %s", (f"stage_{table}",)):
            existing_stage = [name for name in TABLES if rows(cursor, "SHOW TABLES LIKE %s", (f"stage_{name}",))]
            counts = {name: rows(cursor, f"SELECT COUNT(*) AS n FROM stage_{name}")[0]["n"] for name in existing_stage}
            if any(counts.values()):
                raise RuntimeError(f"Staging tables already contain rows and need review: {counts}")
            cursor.execute("SET FOREIGN_KEY_CHECKS=0")
            for name in reversed(existing_stage):
                cursor.execute(f"DROP TABLE stage_{name}")
            cursor.execute("SET FOREIGN_KEY_CHECKS=1")
            break
    for statement in staged:
        cursor.execute(statement)


def insert_many(cursor, table, columns, values):
    if not values:
        return
    fields = ",".join(f"`{x}`" for x in columns)
    marks = ",".join(["%s"] * len(columns))
    cursor.executemany(f"INSERT INTO stage_{table} ({fields}) VALUES ({marks})", values)


def migrate(cursor):
    names = {r["Tables_in_" + os.environ["DB_NAME"]] for r in rows(cursor, "SHOW TABLES")}
    required = {"users", "departments", "doctors", "patients", "appointments", "operations", "medicines", "sessions", *SINGULAR}
    if not required.issubset(names):
        raise RuntimeError("The expected legacy schema is incomplete; no migration was run.")
    for table in SINGULAR:
        count = rows(cursor, f"SELECT COUNT(*) AS n FROM `{table}`")[0]["n"]
        if count:
            raise RuntimeError(f"Legacy copy `{table}` contains {count} rows and needs duplicate resolution before staging.")
    active_sessions = rows(cursor, "SELECT COUNT(*) AS n FROM sessions WHERE expires > UNIX_TIMESTAMP()")[0]["n"]
    if active_sessions:
        raise RuntimeError(f"Found {active_sessions} unexpired sessions. Resolve session ownership before migration.")
    stage_ddl(cursor)

    depts = rows(cursor, "SELECT id,name,description,location FROM departments ORDER BY id")
    insert_many(cursor, "departments", ["department_id", "name", "description"],
                [(x["id"], x["name"], "\n".join(v for v in [x["description"], f'Location: {x["location"]}' if x["location"] else None] if v) or None) for x in depts])

    users = rows(cursor, "SELECT id,name,email,password,role,active,created_at FROM users ORDER BY id")
    user_map = {x["id"]: x for x in users}
    insert_many(cursor, "users", ["user_id", "email", "password_hash", "role", "display_name", "is_active", "created_at"],
                [(x["id"], x["email"].strip().lower(), pbkdf2(x["password"]), x["role"].upper(), x["name"], bool(x["active"]), x["created_at"]) for x in users])

    doctors = rows(cursor, "SELECT id,user_id,specialization,department_id,phone,availability FROM doctors ORDER BY id")
    for x in doctors:
        if x["user_id"] not in user_map or not x["department_id"]:
            raise RuntimeError(f"Doctor {x['id']} lacks a user or department mapping.")
    def split_name(value):
        parts = (value or "Unknown").strip().split(maxsplit=1)
        return parts[0], parts[1] if len(parts) > 1 else ""
    doctor_values = []
    for x in doctors:
        first, last = split_name(user_map[x["user_id"]]["name"])
        doctor_values.append((x["id"], x["user_id"], x["department_id"], first, last, x["specialization"], x["availability"], x["phone"], None, None))
    insert_many(cursor, "doctors", ["doctor_id", "user_id", "department_id", "first_name", "last_name", "specialization", "availability", "phone", "years_experience", "degree"], doctor_values)

    patients = rows(cursor, "SELECT id,user_id,date_of_birth,gender,phone,address,doctor_id FROM patients ORDER BY id")
    patient_values = []
    for x in patients:
        if x["user_id"] not in user_map:
            raise RuntimeError(f"Patient {x['id']} has no linked account.")
        user = user_map[x["user_id"]]
        first, last = split_name(user["name"])
        patient_values.append((x["id"], x["user_id"], x["doctor_id"], first, last, x["date_of_birth"], x["gender"], x["phone"], user["email"], None, x["address"], None, None))
    insert_many(cursor, "patients", ["patient_id", "user_id", "primary_doctor_id", "first_name", "last_name", "date_of_birth", "gender", "phone", "email", "blood_group", "address", "emergency_contact_name", "emergency_contact_phone"], patient_values)

    apps = rows(cursor, "SELECT id,patient_id,doctor_id,appointment_date,appointment_time,reason,status,created_at FROM appointments ORDER BY id")
    insert_many(cursor, "appointments", ["appointment_id", "patient_id", "doctor_id", "scheduled_at", "reason", "status", "notes", "created_at"],
                [(x["id"], x["patient_id"], x["doctor_id"], datetime_join(x["appointment_date"], x["appointment_time"]), x["reason"], str(x["status"]).lower(), None, x["created_at"]) for x in apps])
    ops = rows(cursor, "SELECT id,patient_id,doctor_id,operation_name,operation_date,status,notes FROM operations ORDER BY id")
    insert_many(cursor, "operations", ["operation_id", "patient_id", "lead_doctor_id", "procedure_name", "operation_at", "follow_up_at", "status", "report_summary"],
                [(x["id"], x["patient_id"], x["doctor_id"], x["operation_name"], datetime_join(x["operation_date"], None), None, str(x["status"]).lower(), x["notes"]) for x in ops])
    meds = rows(cursor, "SELECT id,name,description,stock_quantity,price,expiry_date FROM medicines ORDER BY id")
    insert_many(cursor, "medicines", ["medicine_id", "name", "category", "description", "manufacturer", "stock_quantity", "unit_price", "expiry_date"],
                [(x["id"], x["name"], None, x["description"], None, x["stock_quantity"], x["price"], x["expiry_date"]) for x in meds])
    return {"departments": len(depts), "users": len(users), "doctors": len(doctors), "patients": len(patients), "appointments": len(apps), "operations": len(ops), "medicines": len(meds), "sessions": 0}


def datetime_join(day, time):
    from datetime import datetime, time as time_type
    if isinstance(day, datetime):
        return day
    if time is None:
        time = time_type.min
    elif not isinstance(time, time_type):
        seconds = int(time.total_seconds())
        time = time_type(seconds // 3600, (seconds % 3600) // 60, seconds % 60)
    return datetime.combine(day, time)


def validate(cursor, expected):
    result = {}
    for table in TABLES:
        result[table] = rows(cursor, f"SELECT COUNT(*) AS n FROM stage_{table}")[0]["n"]
    if any(result[key] != value for key, value in expected.items()):
        raise RuntimeError(f"Staged counts differ from source expectation: {result}")
    checks = {
        "patients_without_user": "SELECT COUNT(*) AS n FROM stage_patients p LEFT JOIN stage_users u ON u.user_id=p.user_id WHERE p.user_id IS NOT NULL AND u.user_id IS NULL",
        "patients_without_primary_doctor": "SELECT COUNT(*) AS n FROM stage_patients p LEFT JOIN stage_doctors d ON d.doctor_id=p.primary_doctor_id WHERE p.primary_doctor_id IS NOT NULL AND d.doctor_id IS NULL",
        "appointments_without_patient": "SELECT COUNT(*) AS n FROM stage_appointments a LEFT JOIN stage_patients p ON p.patient_id=a.patient_id WHERE p.patient_id IS NULL",
        "appointments_without_doctor": "SELECT COUNT(*) AS n FROM stage_appointments a LEFT JOIN stage_doctors d ON d.doctor_id=a.doctor_id WHERE d.doctor_id IS NULL",
        "operations_without_patient": "SELECT COUNT(*) AS n FROM stage_operations o LEFT JOIN stage_patients p ON p.patient_id=o.patient_id WHERE p.patient_id IS NULL",
    }
    fk_errors = {name: rows(cursor, sql)[0]["n"] for name, sql in checks.items()}
    if any(fk_errors.values()):
        raise RuntimeError(f"Staged relationship checks failed: {fk_errors}")
    return result


def main():
    if len(sys.argv) != 2 or sys.argv[1] != "stage":
        raise SystemExit("Usage: python migrate.py stage")
    db = connect()
    try:
        with db.cursor() as cursor:
            counts = migrate(cursor)
            db.commit()
            verified = validate(cursor, counts)
            db.commit()
        print("Staging migration complete; original tables remain unchanged.")
        print("Verified staged rows:", verified)
        print("Next: review mapping and validation, then explicitly authorize legacy-table cleanup before promotion.")
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()


if __name__ == "__main__":
    main()
