# FastAPI + SQLAlchemy Lab Documentation

## Purpose

`FastAPI_MYSQL` is a compact asynchronous FastAPI lab for registering network devices and recording status-change alerts. It demonstrates FastAPI validation, SQLAlchemy 2.0 async sessions, Pydantic schemas, transactional writes, eager loading, and SQLite/MySQL switching.

## Folder Structure

```text
FastAPI_MYSQL/
├── fastapi_sqlalchemy_lab.py
├── test_fastapi_sqlalchemy.py
├── README.md
└── DOCUMENTATION.md
```

## Setup

Python 3.10 or later is recommended.

```bash
cd FastAPI_MYSQL
python -m venv .venv
source .venv/bin/activate
python -m pip install fastapi uvicorn sqlalchemy aiosqlite aiomysql pydantic httpx pytest pytest-asyncio
```

## Run

```bash
uvicorn fastapi_sqlalchemy_lab:app --reload
```

Open:

- API docs: `http://127.0.0.1:8000/docs`
- OpenAPI: `http://127.0.0.1:8000/openapi.json`

Tables are created on application startup.

## Database Configuration

SQLite is the default:

```text
netpulse_lab.db
```

Use MySQL by setting `DATABASE_URL`:

```bash
export DATABASE_URL='mysql+aiomysql://user:password@localhost:3306/netpulse_db?charset=utf8mb4'
uvicorn fastapi_sqlalchemy_lab:app --reload
```

The target MySQL database must already exist, and the configured account must be able to create tables.

## API

| Method | Path | Purpose |
|---|---|---|
| `POST` | `/devices` | Register a device and create an initial `INFO` alert |
| `GET` | `/devices` | List devices with eager-loaded alerts |
| `PATCH` | `/devices/{device_id}/status` | Change status and append a `WARNING` alert |

Example:

```bash
curl -X POST http://127.0.0.1:8000/devices \
  -H 'Content-Type: application/json' \
  -d '{"hostname":"cisco-core-01","ip_address":"10.20.1.10"}'
```

Duplicate hostnames return `409 Conflict`. Unknown device IDs return `404 Not Found`.

## Tests

```bash
cd FastAPI_MYSQL
pytest -q
```

Tests use an isolated SQLite database by default. For an external test database, set `TEST_DATABASE_URL` to a dedicated empty database.

## Learning Points

- Async SQLAlchemy sessions and ORM relationships
- Pydantic request and response validation
- Atomic device-and-alert writes
- Eager loading to avoid async lazy loading during serialization
- Conflict and missing-resource behavior

## Scope

This is a learning lab, not a production monitoring service. It does not include authentication, authorization, SNMP polling, or device discovery.
