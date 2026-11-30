from copy import deepcopy
from typing import Any


def device_document(device: dict[str, Any]) -> dict[str, Any]:
    document = deepcopy(device)
    document.setdefault("location", None)
    return document


def alert_document(alert: dict[str, Any]) -> dict[str, Any]:
    return deepcopy(alert)


def strip_id(document: dict[str, Any] | None) -> dict[str, Any] | None:
    if document is None:
        return None
    result = deepcopy(document)
    result.pop("_id", None)
    result.setdefault("location", None)
    return result


def ensure_indexes(db) -> None:
    from app.config import ALERTS_COLLECTION, DEVICES_COLLECTION

    db[DEVICES_COLLECTION].create_index("device_id", unique=True, name="device_id_1")
    db[ALERTS_COLLECTION].create_index("device_id", name="alerts_device_id_1")
    db[ALERTS_COLLECTION].create_index("timestamp", name="alerts_timestamp_1")
