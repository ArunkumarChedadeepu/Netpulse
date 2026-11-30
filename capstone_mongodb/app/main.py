from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.config import REPOSITORY
from app.db.collections import ensure_indexes
from app.db.mongo import close_client, get_db
from app.repositories.mongo_device_repository import MongoDeviceRepository
from app.routes import devices


@asynccontextmanager
async def lifespan(app: FastAPI):
    if REPOSITORY == "mongo":
        db = get_db()
        ensure_indexes(db)
        devices.configure_repository(MongoDeviceRepository())
    yield
    close_client()


app = FastAPI(title="Netpulse Device API", lifespan=lifespan)
app.include_router(devices.router)
