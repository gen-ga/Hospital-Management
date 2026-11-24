"""Promote validated stage_* tables only with explicit destructive-cleanup confirmation."""
import os
import sys
from pathlib import Path

import pymysql
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent
load_dotenv(ROOT / ".env")
TABLES = ["departments", "users", "doctors", "patients", "appointments", "operations", "rooms", "room_visits", "medicines", "prescriptions", "prescription_items", "reports", "sessions"]
LEGACY = ["appointment", "department", "doctor", "medicine", "operation", "patient", "appointments", "departments", "doctors", "medicines", "operations", "patients", "sessions", "users"]


def main():
    if len(sys.argv) != 2 or sys.argv[1] != "--confirm-drop-legacy":
        raise SystemExit("Destructive cleanup requires: python promote_migration.py --confirm-drop-legacy")
    if not (ROOT / "backups" / "hospital_management_pre_fastapi_20261011_142104.sql").is_file():
        raise SystemExit("Expected verified pre-migration backup is missing; refusing cleanup.")
    db = pymysql.connect(host=os.getenv("DB_HOST", "127.0.0.1"), port=int(os.getenv("DB_PORT", "3306")), user=os.environ["DB_USER"], password=os.environ["DB_PASSWORD"], database=os.environ["DB_NAME"], charset="utf8mb4", autocommit=True)
    try:
        with db.cursor() as cursor:
            cursor.execute("SHOW TABLES")
            existing = {row[0] for row in cursor.fetchall()}
            if not all(f"stage_{name}" in existing for name in TABLES):
                raise SystemExit("One or more staging tables are missing; no cleanup performed.")
            if any(f"legacy_{name}" in existing for name in LEGACY):
                raise SystemExit("A legacy_* table already exists; inspect the partially completed promotion before continuing.")
            # Keep rollback possible until all new table names are installed.
            rename = [f"`{name}` TO `legacy_{name}`" for name in LEGACY]
            rename += [f"`stage_{name}` TO `{name}`" for name in TABLES]
            cursor.execute("RENAME TABLE " + ", ".join(rename))
            cursor.execute("SET FOREIGN_KEY_CHECKS=0")
            cursor.execute("DROP TABLE " + ", ".join(f"`legacy_{name}`" for name in LEGACY))
            cursor.execute("SET FOREIGN_KEY_CHECKS=1")
            cursor.execute("SHOW TABLES")
            final = sorted(row[0] for row in cursor.fetchall())
            if final != sorted(TABLES):
                raise RuntimeError(f"Expected exactly target tables; found {final}")
            print("Promoted and verified all 13 application tables.")
    finally:
        db.close()


if __name__ == "__main__":
    main()
