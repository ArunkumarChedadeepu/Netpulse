import os
import time
from datetime import datetime, timezone

import requests

backend_url = os.getenv("BACKEND_URL", "http://localhost:8000").rstrip("/")
interval = int(os.getenv("POLL_INTERVAL", "30"))
subnet = os.getenv("CISCO_TARGET_SUBNET", "192.168.10.0/24")

while True:
    timestamp = datetime.now(timezone.utc).isoformat()
    try:
        response = requests.get(f"{backend_url}/health", timeout=5)
        print(
            f"[{timestamp}] Poll cycle for {subnet}: backend status={response.status_code}",
            flush=True,
        )
    except requests.RequestException as exc:
        print(f"[{timestamp}] Poll cycle for {subnet}: backend unavailable ({exc})", flush=True)
    time.sleep(interval)
