import os

from dotenv import load_dotenv

load_dotenv()

MONGODB_URI = os.getenv("MONGODB_URI", "mongodb://localhost:27017")
MONGODB_DB_NAME = os.getenv("MONGODB_DB_NAME", "netpulse_db")
DEVICES_COLLECTION = os.getenv("DEVICES_COLLECTION", "devices")
ALERTS_COLLECTION = os.getenv("ALERTS_COLLECTION", "alerts")
REPOSITORY = os.getenv("REPOSITORY", "memory").lower()
CORS_ORIGINS = [
    origin.strip()
    for origin in os.getenv(
        "CORS_ORIGINS",
        "http://localhost:5173,http://127.0.0.1:5173",
    ).split(",")
    if origin.strip()
]
