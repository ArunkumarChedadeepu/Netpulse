import os

from fastapi import APIRouter, HTTPException, status

from app.models import AlertResponse, DeviceCreate, DeviceResponse, StatusUpdate
from app.repositories.device_repository import InMemoryDeviceRepository
from app.services.device_service import (
    DeviceAlreadyExistsError,
    DeviceNotFoundError,
    DeviceService,
)

router = APIRouter()

_repository = InMemoryDeviceRepository()
_service = DeviceService(_repository)


def configure_repository(repository) -> None:
    global _repository, _service
    _repository = repository
    _service = DeviceService(repository)


@router.post("/devices", response_model=DeviceResponse, status_code=status.HTTP_201_CREATED, responses={409: {"description": "Device ID already exists"}})
def register_device(payload: DeviceCreate):
    try:
        return _service.register(payload.model_dump())
    except DeviceAlreadyExistsError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc


@router.get("/devices", response_model=list[DeviceResponse])
def list_devices():
    return _service.list()


@router.get("/devices/{device_id}", response_model=DeviceResponse, responses={404: {"description": "Device not found"}})
def get_device(device_id: str):
    try:
        return _service.get(device_id)
    except DeviceNotFoundError as exc:
        raise HTTPException(status_code=404, detail=f"Device '{device_id}' not found") from exc


@router.patch("/devices/{device_id}/status", response_model=DeviceResponse, responses={404: {"description": "Device not found"}})
def update_status(device_id: str, payload: StatusUpdate):
    try:
        return _service.update_status(device_id, payload.status)
    except DeviceNotFoundError as exc:
        raise HTTPException(status_code=404, detail=f"Device '{device_id}' not found") from exc


@router.get("/alerts", response_model=list[AlertResponse])
def list_alerts():
    return _repository.list_alerts()


@router.get("/health")
def health():
    return {"status": "ok"}
