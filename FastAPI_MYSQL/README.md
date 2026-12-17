# NetPulse FastAPI + SQLAlchemy Lab

See [DOCUMENTATION.md](DOCUMENTATION.md) for the complete folder guide.

A small asynchronous REST API for registering network devices and tracking status-change alerts. It demonstrates FastAPI, SQLAlchemy 2.0 async sessions, Pydantic v2 schemas, transactional writes, and eager loading of related records.

## At a Glance

- **Devices:** hostname, IP address, status, and creation time.
- **Alerts:** severity and message, linked to a device.
- **Default database:** local SQLite file at `netpulse_lab.db`.
- **Optional database:** MySQL through the async `aiomysql` driver.
- **Interactive API reference:** `/docs` when the server is running.

## Project Contents

| File | Purpose |
| --- | --- |
| `fastapi_sqlalchemy_lab.py` | FastAPI application, database setup, SQLAlchemy models, schemas, and routes. |
| `test_fastapi_sqlalchemy.py` | Async API tests using an isolated SQLite database by default. |
| `netpulse_lab.db` | Local SQLite database created by the application; it may appear after startup. |

## Setup and Run

Python 3.10 or later is recommended. From this folder, create and activate a virtual environment, then install the application and test dependencies:

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install fastapi uvicorn sqlalchemy aiosqlite aiomysql pydantic httpx pytest pytest-asyncio
```

Start the API:

```bash
uvicorn fastapi_sqlalchemy_lab:app --reload
```

Open <http://127.0.0.1:8000/docs> for the interactive Swagger UI. The tables are created when the application starts.

## API Endpoints

| Method | Path | Purpose | Success response |
| --- | --- | --- | --- |
| `POST` | `/devices` | Register a device and create its initial `INFO` alert. | `201 Created` with the device and alert. |
| `GET` | `/devices` | List devices with their alerts. | `200 OK` with a device array. |
| `PATCH` | `/devices/{device_id}/status?new_status=...` | Update a device status and append a `WARNING` alert. | `200 OK` with the updated device. |

A duplicate hostname returns `409 Conflict`; updating an unknown device returns `404 Not Found`.

Example device registration:

```bash
curl -X POST http://127.0.0.1:8000/devices \
  -H 'Content-Type: application/json' \
  -d '{"hostname":"cisco-core-01","ip_address":"10.20.1.10"}'
```

## Database Configuration

The application uses SQLite unless `DATABASE_URL` is set. Example MySQL configuration:

```bash
export DATABASE_URL='mysql+aiomysql://user:password@localhost:3306/netpulse_db?charset=utf8mb4'
uvicorn fastapi_sqlalchemy_lab:app --reload
```

Use a database that already exists and ensure the configured account can create tables. MySQL connection pooling is enabled by the application when this URL is selected.

## Tests

Run the async API tests with:

```bash
pytest -q
```

Tests default to an in-memory SQLite database. To use another database, set `TEST_DATABASE_URL` to a **dedicated, empty test database**: the fixture refuses to run when the lab tables already exist and removes the tables it created after testing.

## Presentation Notes

**Short description:** “NetPulse is a compact async API for onboarding network devices and recording operational alerts. It combines FastAPI request validation with SQLAlchemy transactions and related alert records.”

**Suggested 3-part walkthrough:**

1. Show `POST /devices`: a device and its initial alert are committed together; duplicate hostnames produce a conflict response.
2. Show `PATCH /devices/{id}/status`: the new status and a warning alert are saved in one transaction.
3. Show `GET /devices` and `/docs`: device records are returned with their alerts, and the endpoints are explorable interactively.

**Technical points to highlight:** typed ORM models and Pydantic schemas; async session dependency; transaction boundaries; eager loading of alerts to avoid async lazy-loading during response serialization; tests for success and error paths.

**Scope note:** this is a learning lab, not a production-ready monitoring service. It has no authentication or authorization, accepts status strings without an allowed-value list, and uses `create_all` rather than a migration system. SQLAlchemy SQL echo is enabled, so database statements are logged during development.
