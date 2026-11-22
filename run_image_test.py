import os
import subprocess
import time
import requests

BASE = "http://127.0.0.1:8000"
REPORT = "IMAGE_INFERENCE_REPORT.txt"

with open(REPORT, "w") as f:
    f.write("QUANTUM HYBRID - IMAGE INFERENCE TEST\n")

def log(s):
    print(s)
    with open(REPORT, "a") as f:
        f.write(s + "\n")

key = os.getenv("API_KEY") or os.getenv("BACKEND_API_KEY")
if not key:
    log("BLOCKED: API_KEY/BACKEND_API_KEY environment variable not set.")
    log("No API key was printed or requested.")
    raise SystemExit(1)

try:
    r = requests.get(BASE + "/health", timeout=10)
    log(f"HEALTH STATUS: {r.status_code}")
    log(r.text[:1500])
except Exception as e:
    log(f"SERVER NOT REACHABLE: {e}")
    raise SystemExit(1)

try:
    with open("data/samples/sample.jpg", "rb") as img:
        r = requests.post(
            BASE + "/api/v1/analyze",
            headers={"X-API-Key": key},
            files={"file": ("sample.jpg", img, "image/jpeg")},
            data={"target_dimension": "4"},
            timeout=300
        )
    log(f"INFERENCE HTTP STATUS: {r.status_code}")
    log(r.text[:8000])
except Exception as e:
    log(f"INFERENCE ERROR: {type(e).__name__}: {e}")

log("REPORT COMPLETE: " + REPORT)
