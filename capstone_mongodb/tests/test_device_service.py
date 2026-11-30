import pytest

from app.repositories.device_repository import InMemoryDeviceRepository
from app.services.device_service import (
    DeviceAlreadyExistsError,
    DeviceNotFoundError,
    DeviceService,
)


@pytest.fixture
def service():
    return DeviceService(InMemoryDeviceRepository())


def device(status="online"):
    return {
        "device_id": "RTR-101",
        "name": "Branch Router",
        "device_type": "router",
        "ip_address": "192.168.10.1",
        "status": status,
    }


def test_registration(service):
    stored = service.register(device())
    assert stored["device_id"] == "RTR-101"
    assert service.get("RTR-101") == stored


def test_duplicate_registration(service):
    service.register(device())
    with pytest.raises(DeviceAlreadyExistsError):
        service.register(device())


def test_missing_device(service):
    with pytest.raises(DeviceNotFoundError):
        service.get("missing")
    with pytest.raises(DeviceNotFoundError):
        service.update_status("missing", "offline")


def test_initial_offline_registration_creates_no_alert(service):
    service.register(device(status="offline"))
    assert service.repository.list_alerts() == []


def test_online_to_offline_creates_one_alert(service):
    service.register(device())
    service.update_status("RTR-101", "offline")
    alerts = service.repository.list_alerts()
    assert len(alerts) == 1
    assert alerts[0]["device_id"] == "RTR-101"
    assert alerts[0]["message"]
    assert alerts[0]["timestamp"]


def test_repeated_offline_keeps_one_alert(service):
    service.register(device())
    service.update_status("RTR-101", "offline")
    service.update_status("RTR-101", "offline")
    assert len(service.repository.list_alerts()) == 1
