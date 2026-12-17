# NetPulse MongoDB Capstone Documentation

## Purpose

`capstone_mongodb` is a modular FastAPI and React capstone for a network-device registry. It supports an in-memory repository or MongoDB persistence and includes a Vite frontend.

## Folder Structure

```text
capstone_mongodb/
├── app/
│   ├── db/
│   ├── repositories/
│   ├── routes/
│   ├── services/
│   ├── config.py
│   ├── models.py
│   └── main.py
├── frontend/
│   ├── src/
│   ├── package.json
│   └── vite.config.ts
├── tests/
├── requirements.txt
├── .env.example
└── README.md
```

## Backend Setup

```bash
cd capstone_mongodb
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m uvicorn app.main:app --reload
```

Open `http://127.0.0.1:8000/docs`.

## Frontend Setup

Start the backend, then:

```bash
cd capstone_mongodb/frontend
npm install
cp .env.example .env
npm run dev
```

Open `http://localhost:5173`. Set `VITE_API_BASE_URL` in `.env` when the API uses a non-default URL.

Set `CORS_ORIGINS` on the backend for frontend origins outside `http://localhost:5173`.

Build production assets:

```bash
npm run build
```

## Repository Modes

The default repository is in-memory. MongoDB is available by copying `.env.example` to `.env`, setting:

```text
REPOSITORY=mongo
MONGO_URI=<MongoDB connection URI>
```

For local MongoDB or MongoDB Atlas, start the database and ensure network access. The service exposes the same API routes and business rules in both modes.

Initialize indexes and verify the database:

```bash
python -c "from app.db.mongo import get_db; from app.db.collections import ensure_indexes; db=get_db(); ensure_indexes(db); print(db.list_collection_names(), db.devices.index_information())"
python -m uvicorn app.main:app --reload
```

## API Behavior

The API supports device registration, lookup, listing, status updates, alert listing, health checks, and offline-alert deduplication.

Offline alert walkthrough:

1. Create device `RTR-101` with status `online`.
2. Change status to `offline`.
3. Change status to `offline` again.
4. List alerts and confirm only one alert was created.

## Testing

```bash
cd capstone_mongodb
python -m pytest -q
```

Tests cover CORS, device service rules, repository behavior, and API integration where configured.

## Architecture

- `routes/` validates HTTP requests and maps domain errors to responses.
- `services/` owns registration and status-transition rules.
- `repositories/` owns storage adapters.
- `db/` owns MongoDB or in-memory configuration dependencies.
- `frontend/` provides the browser interface.
