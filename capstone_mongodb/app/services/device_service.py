from typing import Protocol, Any

from app.events import create_offline_alert


class DeviceAlreadyExistsError(Exception):
    pass


class DeviceNotFoundError(Exception):
    pass


class DeviceRepository(Protocol):
    def add_device(self, device: dict[str, Any]) -> dict[str, Any] | None: ...
    def list_devices(self) -> list[dict[str, Any]]: ...
    def get_device(self, device_id: str) -> dict[str, Any] | None: ...
    def update_status(self, device_id: str, status: str) -> dict[str, Any] | None: ...
    def save_alert(self, alert: dict[str, Any]) -> dict[str, Any]: ...
    def list_alerts(self) -> list[dict[str, Any]]: ...


class DeviceService:
    def __init__(self, repository: DeviceRepository) -> None:
        self.repository = repository

    def register(self, device: dict[str, Any]) -> dict[str, Any]:
        stored = self.repository.add_device(device)
        if stored is None:
            raise DeviceAlreadyExistsError(device["device_id"])
        return stored

    def list(self) -> list[dict[str, Any]]:
        return self.repository.list_devices()

    def get(self, device_id: str) -> dict[str, Any]:
        device = self.repository.get_device(device_id)
        if device is None:
            raise DeviceNotFoundError(device_id)
        return device

    def update_status(self, device_id: str, status: str) -> dict[str, Any]:
        existing = self.repository.get_device(device_id)
        if existing is None:
            raise DeviceNotFoundError(device_id)

        changed_to_offline = existing["status"] == "online" and status == "offline"
        updated = self.repository.update_status(device_id, status)
        if changed_to_offline:
            create_offline_alert(self.repository, device_id)
        return updated
