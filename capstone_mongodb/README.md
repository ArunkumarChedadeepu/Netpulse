# Netpulse Device API

See [DOCUMENTATION.md](DOCUMENTATION.md) for the complete folder guide.

A modular FastAPI device registry with an in-memory repository by default and optional MongoDB persistence.

## Start

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m uvicorn app.main:app --reload
```

Open http://127.0.0.1:8000/docs.

## React frontend

Start the backend, then in a second terminal:

```bash
cd frontend
npm install
cp .env.example .env
npm run dev
```

Open http://localhost:5173. The frontend displays API health, lists and registers
devices, updates device status, and shows alerts. Set `VITE_API_BASE_URL` in
`frontend/.env` to point it at a different API URL. Set the backend
`CORS_ORIGINS` environment variable to a comma-separated list of allowed browser
origins if the frontend is served from somewhere other than `http://localhost:5173`.

Build the frontend with `cd frontend && npm run build`.

## Test

```bash
python -m pytest -q
```

## Swagger offline-alert test

1. POST `/devices` with device ID `RTR-101` and status `online`.
2. PATCH `/devices/RTR-101/status` with `{"status":"offline"}`.
3. PATCH it again with the same status.
4. GET `/alerts`; there should be exactly one alert.

FastAPI builds `/openapi.json` from the Pydantic models, route definitions, response models, and documented status responses.

## MongoDB mode

Copy `.env.example` to `.env`, set `REPOSITORY=mongo`, and start MongoDB locally or provide an Atlas URI.

```bash
python -c "from app.db.mongo import get_db; from app.db.collections import ensure_indexes; db = get_db(); ensure_indexes(db); print(db.list_collection_names(), db.devices.index_information())"
python -m uvicorn app.main:app --reload
```

The Mongo repository keeps the same six routes and `DeviceService` rules. A document may omit `location`; reads default it to `null` for backward compatibility.
