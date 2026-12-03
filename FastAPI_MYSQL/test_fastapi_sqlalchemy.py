import os

import pytest
import pytest_asyncio
from httpx import ASGITransport, AsyncClient
from sqlalchemy import func, inspect, select
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from fastapi_sqlalchemy_lab import AlertEvent, Base, DeviceNode, app, get_db


TEST_DB_URL = os.getenv("TEST_DATABASE_URL", "sqlite+aiosqlite:///:memory:")


@pytest_asyncio.fixture
async def test_session():
    engine = create_async_engine(TEST_DB_URL)
    tables_created = False
    try:
        async with engine.begin() as conn:
            existing_tables = await conn.run_sync(
                lambda sync_conn: set(inspect(sync_conn).get_table_names())
            )
            if existing_tables.intersection(Base.metadata.tables):
                raise RuntimeError(
                    "Test database already contains lab tables; use a dedicated empty database."
                )
            await conn.run_sync(Base.metadata.create_all)
            tables_created = True

        session_factory = async_sessionmaker(
            bind=engine, class_=AsyncSession, expire_on_commit=False
        )
        async with session_factory() as session:
            yield session
    finally:
        try:
            if tables_created:
                async with engine.begin() as conn:
                    await conn.run_sync(Base.metadata.drop_all)
        finally:
            await engine.dispose()


@pytest_asyncio.fixture
async def client(test_session: AsyncSession):
    async def override_get_db():
        yield test_session

    previous_override = app.dependency_overrides.get(get_db)
    app.dependency_overrides[get_db] = override_get_db
    try:
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://testserver") as client:
            yield client
    finally:
        if previous_override is None:
            app.dependency_overrides.pop(get_db, None)
        else:
            app.dependency_overrides[get_db] = previous_override


@pytest.mark.asyncio
async def test_onboard_device_creates_node_and_initial_alert(client: AsyncClient):
    resp = await client.post(
        "/devices",
        json={"hostname": "cisco-core-01", "ip_address": "10.20.1.10"},
    )
    assert resp.status_code == 201
    data = resp.json()
    assert data["hostname"] == "cisco-core-01"
    assert data["status"] == "ACTIVE"
    assert len(data["alerts"]) == 1
    assert data["alerts"][0]["severity"] == "INFO"


@pytest.mark.asyncio
async def test_duplicate_hostname_returns_409_and_rolls_back_atomically(
    client: AsyncClient, test_session: AsyncSession
):
    payload = {"hostname": "dist-sw-02", "ip_address": "10.20.2.20"}
    first = await client.post("/devices", json=payload)
    assert first.status_code == 201
    duplicate = await client.post("/devices", json=payload)
    assert duplicate.status_code == 409
    alert_count = (await test_session.execute(select(func.count(AlertEvent.id)))).scalar_one()
    node_count = (await test_session.execute(select(func.count(DeviceNode.id)))).scalar_one()
    assert alert_count == 1
    assert node_count == 1


@pytest.mark.asyncio
async def test_update_status_appends_warning_alert_and_lists_devices(client: AsyncClient):
    created_resp = await client.post(
        "/devices", json={"hostname": "wan-gw-01", "ip_address": "172.16.0.1"}
    )
    assert created_resp.status_code == 201
    device_id = created_resp.json()["id"]
    patch_resp = await client.patch(
        f"/devices/{device_id}/status", params={"new_status": "MAINTENANCE"}
    )
    assert patch_resp.status_code == 200
    updated = patch_resp.json()
    assert updated["status"] == "MAINTENANCE"
    assert len(updated["alerts"]) == 2
    assert updated["alerts"][-1]["severity"] == "WARNING"
    list_resp = await client.get("/devices")
    assert list_resp.status_code == 200
    assert len(list_resp.json()) == 1


@pytest.mark.asyncio
async def test_update_nonexistent_device_returns_404(client: AsyncClient):
    resp = await client.patch("/devices/9999/status", params={"new_status": "OFFLINE"})
    assert resp.status_code == 404