from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import CORS_ORIGINS, REPOSITORY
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
app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.include_router(devices.router)
