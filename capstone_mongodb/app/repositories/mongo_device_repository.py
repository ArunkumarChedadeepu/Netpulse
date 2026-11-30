from copy import deepcopy
from typing import Any

from pymongo.errors import DuplicateKeyError

from app.config import ALERTS_COLLECTION, DEVICES_COLLECTION
from app.db.collections import alert_document, device_document, strip_id
from app.db.mongo import get_db
from app.services.device_service import DeviceAlreadyExistsError


class MongoDeviceRepository:
    def __init__(self) -> None:
        db = get_db()
        self.devices = db[DEVICES_COLLECTION]
        self.alerts = db[ALERTS_COLLECTION]

    def add_device(self, device: dict[str, Any]) -> dict[str, Any] | None:
        try:
            self.devices.insert_one(device_document(device))
        except DuplicateKeyError as exc:
            raise DeviceAlreadyExistsError(device["device_id"]) from exc
        return strip_id(self.devices.find_one({"device_id": device["device_id"]}))

    def list_devices(self) -> list[dict[str, Any]]:
        return [result for document in self.devices.find({}) if (result := strip_id(document)) is not None]

    def get_device(self, device_id: str) -> dict[str, Any] | None:
        return strip_id(self.devices.find_one({"device_id": device_id}))

    def update_status(self, device_id: str, status: str) -> dict[str, Any] | None:
        self.devices.update_one({"device_id": device_id}, {"$set": {"status": status}})
        return self.get_device(device_id)

    def save_alert(self, alert: dict[str, Any]) -> dict[str, Any]:
        result = alert_document(alert)
        inserted = self.alerts.insert_one(result)
        result.pop("_id", None)
        result.setdefault("_id", inserted.inserted_id)
        result.pop("_id", None)
        return deepcopy(result)

    def list_alerts(self) -> list[dict[str, Any]]:
        return [strip_id(document) for document in self.alerts.find({}).sort("timestamp", 1)]
