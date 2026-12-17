import os
from datetime import datetime, timezone

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(title="NetPulse API", version="1.0.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

DEVICES = [
    {"id": 1, "hostname": "edge-sw-01", "address": "192.168.10.11", "type": "Catalyst Switch", "status": "online", "cpu": 28, "latency_ms": 4},
    {"id": 2, "hostname": "edge-rtr-01", "address": "192.168.10.1", "type": "ISR Router", "status": "online", "cpu": 41, "latency_ms": 7},
    {"id": 3, "hostname": "access-sw-02", "address": "192.168.10.22", "type": "Catalyst Switch", "status": "warning", "cpu": 82, "latency_ms": 18},
]

ALERTS = [
    {"id": 1, "severity": "warning", "device": "access-sw-02", "message": "CPU utilization exceeded 80%", "timestamp": "2026-12-17T09:42:00Z"},
    {"id": 2, "severity": "info", "device": "edge-rtr-01", "message": "SNMPv3 polling completed successfully", "timestamp": "2026-12-17T09:40:30Z"},
]


@app.get("/health")
def health():
    return {
        "status": "healthy",
        "service": "netpulse-backend",
        "environment": os.getenv("ENVIRONMENT", "local"),
        "time": datetime.now(timezone.utc).isoformat(),
    }


@app.get("/devices")
def devices():
    return DEVICES


@app.get("/alerts")
def alerts():
    return ALERTS


@app.post("/ai-explainer")
def ai_explainer(payload: dict):
    alert = payload.get("alert", "Unknown network condition")
    return {
        "summary": "The alert indicates degraded network performance that may require operator review.",
        "recommended_action": "Check interface errors, CPU utilization, and recent configuration changes.",
        "context": alert,
    }
