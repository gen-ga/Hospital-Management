# FastAPI backend

## Run locally

1. Create and activate a Python virtual environment from `backend/`.
2. Install dependencies: `pip install -r requirements.txt`.
3. Configure the MySQL connection and frontend origin in a private `backend/.env` (see `.env.example`). The database has already been migrated; do not rerun the migration or `schema.sql` against it.
4. Start the API from `backend/`: `uvicorn app.main:app --reload --port 8000`.
5. Open the frontend from `frontend/hms/` using `npm start` (port 3000). Set `REACT_APP_API_BASE_URL` only when the API is not at `http://localhost:8000`.

The initial migrated admin account is retained and its password is now verified against a PBKDF2-SHA256 hash. `python -m app.init_admin` is intended only for a fresh database with no admin account. Public registration creates patient accounts only. Use `/docs` during local development to inspect the API.

## Tests

Install `requirements-dev.txt`, then run `python -m unittest discover -s tests -v`. These tests use SQLite and a temporary document directory; they do not create test rows in MySQL. Verify the configured MySQL connection separately with `GET /health`.

See `sql/README.md` for the migration mapping, backup, promotion, and rollback record.
