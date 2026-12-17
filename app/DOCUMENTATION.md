# Parent Application Documentation

## Purpose

The `app/` folder contains the modular FastAPI application at the repository root. It implements a network-device registry with route, service, repository, event, model, and database layers. The default deployment uses MySQL, while an in-memory repository is available for tests and local fallback.

## Structure

```text
app/
├── db/
│   ├── models.py
│   ├── session.py
│   └── __init__.py
├── repositories/
│   ├── device_repository.py
│   ├── mysql_device_repository.py
│   └── __init__.py
├── routes/devices.py
├── services/device_service.py
├── models.py
├── events.py
├── config.py
└── main.py
```

## Layer Responsibilities

- `main.py` creates the FastAPI application and includes the device router.
- `routes/devices.py` handles HTTP validation and maps domain errors to status codes.
- `models.py` defines Pydantic request and response models.
- `services/device_service.py` owns registration and online-to-offline business rules.
- `repositories/` defines repository operations and MySQL persistence.
- `events.py` creates alerts for status transitions.
- `db/models.py` defines SQLAlchemy models.
- `db/session.py` creates SQLAlchemy database infrastructure.
- `config.py` loads database settings from environment variables or `.env`.

## Configuration

The application reads these variables:

```text
DB_HOST
DB_PORT
DB_NAME
DB_USER
DB_PASSWORD
DATABASE_URL
```

`DATABASE_URL` takes precedence. Otherwise, the application constructs:

```text
mysql+pymysql://DB_USER:DB_PASSWORD@DB_HOST:DB_PORT/DB_NAME
```

## Run

From the repository root:

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
alembic upgrade head
uvicorn app.main:app --reload
```

Open `http://127.0.0.1:8000/docs`.

## API Endpoints

- `POST /devices`
- `GET /devices`
- `GET /devices/{device_id}`
- `PATCH /devices/{device_id}/status`
- `GET /alerts`
- `GET /health`

The API does not contact or probe real network devices. It only manages device and alert records.

## Testing

Run repository and service tests from the repository root:

```bash
python -m pytest -q tests
```
