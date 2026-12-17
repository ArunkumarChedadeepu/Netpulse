# Repository Test Suite Documentation

## Purpose

The `tests/` folder verifies the repository-level NetPulse service and repository behavior. Tests use pytest and an isolated in-memory SQLite database where database persistence is required.

## Structure

```text
tests/
├── test_device_service.py
├── test_mysql_device_repository.py
└── __init__.py
```

## Test Categories

### Device Service Tests

`test_device_service.py` runs against both the in-memory repository and a MySQL repository adapter backed by SQLite.

Coverage includes:

- Device registration
- Duplicate registration
- Missing devices
- Initial offline registration
- Online-to-offline alerts
- Alert deduplication
- Optional location preservation

### Repository Tests

`test_mysql_device_repository.py` verifies:

- Device repository round trips
- Defensive copies
- Status updates
- Duplicate registration rollback
- Alert repository round trips

## Run Tests

From the repository root:

```bash
python -m pytest -q tests
```

Run the whole repository suite:

```bash
python -m pytest -q
```

## Database Isolation

Tests create SQLite databases in memory. They do not require a running MySQL server and should not write to the application database.

## Fixtures

`test_device_service.py` supplies an in-memory or SQLite-backed repository fixture. `test_mysql_device_repository.py` creates a fresh SQLAlchemy session around an in-memory SQLite database for each test.

## Adding Tests

Place new tests in `tests/`, use `test_*.py` names, and keep database fixtures isolated. Repository tests should verify data behavior, while service tests should verify business rules independently of HTTP routing.
