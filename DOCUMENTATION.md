# NetPulse Folder Documentation Index

This repository contains multiple NetPulse learning labs and deployment stages. Use the guide for the folder you are working in.

## Project Areas

| Folder | Documentation | Purpose |
|---|---|---|
| [`app/`](app/) | [`app/DOCUMENTATION.md`](app/DOCUMENTATION.md) | Modular root FastAPI application with routes, services, repositories, SQLAlchemy, and MySQL support |
| [`tests/`](tests/) | [`tests/DOCUMENTATION.md`](tests/DOCUMENTATION.md) | Root service and MySQL repository tests |
| [`migrations/`](migrations/) | [`migrations/DOCUMENTATION.md`](migrations/DOCUMENTATION.md) | Alembic schema migrations for the root application |
| [`FastAPI_MYSQL/`](FastAPI_MYSQL/) | [`FastAPI_MYSQL/DOCUMENTATION.md`](FastAPI_MYSQL/DOCUMENTATION.md) | Standalone async FastAPI and SQLAlchemy lab supporting SQLite and MySQL |
| [`capstone_mongodb/`](capstone_mongodb/) | [`capstone_mongodb/DOCUMENTATION.md`](capstone_mongodb/DOCUMENTATION.md) | MongoDB-backed FastAPI and React capstone |
| [`netpulse-k8s-lab/`](netpulse-k8s-lab/) | [`netpulse-k8s-lab/DOCUMENTATION.md`](netpulse-k8s-lab/DOCUMENTATION.md) | Docker Compose and Kubernetes deployment lab |

## Suggested Learning Order

1. Start with the root `app/` and `tests/` folders to learn the modular FastAPI architecture.
2. Review `migrations/` to understand schema evolution.
3. Use `FastAPI_MYSQL/` for the standalone async SQLAlchemy and MySQL lab.
4. Use `capstone_mongodb/` for repository alternatives and the React frontend.
5. Finish with `netpulse-k8s-lab/` for containers and Kubernetes orchestration.

## Repository-Level Commands

Install dependencies:

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

Apply database migrations:

```bash
alembic upgrade head
```

Run the root API:

```bash
uvicorn app.main:app --reload
```

Run repository tests:

```bash
python -m pytest -q
```

Open the API documentation at `http://127.0.0.1:8000/docs`.
