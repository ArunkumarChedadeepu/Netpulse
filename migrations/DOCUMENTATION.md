# Database Migrations Documentation

## Purpose

The `migrations/` folder contains Alembic database migrations for the repository-level NetPulse application. It manages schema creation and changes for device and alert tables without replacing the database manually.

## Structure

```text
migrations/
├── env.py
├── script.py.mako
├── README
└── versions/
    ├── 4ba88b...create_devices_and_alerts_tables.py
    └── 3ea92c...add_optional_device_location.py
```

`alembic.ini` at the repository root identifies `migrations/` as the migration script location.

## Migration Environment

`env.py`:

- Loads `DATABASE_URL` through `app.config`.
- Imports SQLAlchemy metadata from `app.db.models` and `app.db.session`.
- Creates migrations for online and offline Alembic execution modes.
- Uses `compare_type=True` for type comparison during autogeneration.

## Apply Migrations

Run from the repository root:

```bash
alembic upgrade head
```

## Inspect Migration State

```bash
alembic current
alembic history --verbose
```

## Create a New Migration

```bash
alembic revision --autogenerate -m "describe the schema change"
```

Review the generated file before applying it.

## Roll Back

Roll back one revision:

```bash
alembic downgrade -1
```

Roll back to a specific revision:

```bash
alembic downgrade <revision_id>
```

## Existing Migrations

The migration chain includes:

- Initial creation of the devices and alerts tables.
- Addition of an optional device location field.

## Safety

Always back up production data before running a migration. Test migrations against an isolated database, and use a dedicated migration account in MySQL deployments.
