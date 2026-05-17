"""
server.py - FastAPI Backend (Processing / Central Node)
Receives BPM data, detects missing packets, recovers them,
and makes emergency decisions.

RQ3: Logically separated from generator (different process)
RQ4: AI/Recovery via Moving Average (last 5 readings)
RQ5: Decision — Normal / Warning / Emergency
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from collections import deque
from typing import Optional
import time
import threading

app = FastAPI(title="Heart Rate Monitor Server")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def root():
    return {"message": "Heart Rate Monitor API is running", "endpoints": ["/data", "/history", "/status"]}

# ── Shared state (thread-safe via lock) ──────────────────────────
lock = threading.Lock()

MAX_HISTORY = 200  # keep last 200 data points for dashboard

# Each record: {"timestamp": float, "bpm": float|None, "recovered": float, "status": str, "is_recovered": bool}
data_history: list = []

recent_readings: deque = deque(maxlen=5)   # for moving average
consecutive_high: int = 0                  # consecutive seconds above threshold

# Thresholds (BPM)
WARNING_THRESHOLD = 120
EMERGENCY_THRESHOLD = 160
EMERGENCY_CONSECUTIVE = 5  # seconds

last_received_t: Optional[float] = None

# ── Models ───────────────────────────────────────────────────────
class BPMPayload(BaseModel):
    timestamp: float
    bpm: float

# ── Recovery Logic (RQ4) ─────────────────────────────────────────
def recover_bpm() -> Optional[float]:
    """Moving average of last 5 successful readings."""
    if len(recent_readings) == 0:
        return None
    return round(sum(recent_readings) / len(recent_readings), 2)

# ── Decision Logic (RQ5) ─────────────────────────────────────────
def make_decision(bpm: float, is_recovered: bool) -> str:
    global consecutive_high

    if bpm >= EMERGENCY_THRESHOLD:
        consecutive_high += 1
    else:
        consecutive_high = 0

    if consecutive_high >= EMERGENCY_CONSECUTIVE:
        return "EMERGENCY"
    elif bpm >= WARNING_THRESHOLD:
        return "WARNING"
    else:
        return "NORMAL"

# ── Gap detector (runs every 2 seconds) ─────────────────────────
def gap_detector():
    """
    Detects when no data has arrived for >2s and injects a recovered point.
    Simulates the server noticing a 'data blackout'.
    """
    global last_received_t

    while True:
        time.sleep(2)
        with lock:
            if last_received_t is None:
                continue
            gap = time.time() - last_received_t
            if gap > 2.0:
                recovered = recover_bpm()
                if recovered is not None:
                    status = make_decision(recovered, is_recovered=True)
                    record = {
                        "timestamp": round(time.time() % 10000, 1),
                        "bpm": None,
                        "recovered": recovered,
                        "status": status,
                        "is_recovered": True,
                    }
                    data_history.append(record)
                    if len(data_history) > MAX_HISTORY:
                        data_history.pop(0)
                    print(f"[GAP DETECTED] Recovered BPM={recovered} → {status}")

threading.Thread(target=gap_detector, daemon=True).start()

# ── Endpoints ────────────────────────────────────────────────────
@app.post("/data")
def receive_data(payload: BPMPayload):
    global last_received_t

    with lock:
        last_received_t = time.time()
        bpm = payload.bpm

        # Store raw reading for recovery
        recent_readings.append(bpm)

        # Decision
        status = make_decision(bpm, is_recovered=False)

        record = {
            "timestamp": payload.timestamp,
            "bpm": bpm,
            "recovered": bpm,   # not recovered, same value
            "status": status,
            "is_recovered": False,
        }
        data_history.append(record)
        if len(data_history) > MAX_HISTORY:
            data_history.pop(0)

        print(f"[RECEIVED] t={payload.timestamp}s  BPM={bpm}  → {status}")

    return {"status": "ok", "decision": status}


@app.get("/history")
def get_history():
    """Dashboard polls this endpoint for all recent data."""
    with lock:
        return {
            "data": list(data_history),
            "consecutive_high": consecutive_high,
            "warning_threshold": WARNING_THRESHOLD,
            "emergency_threshold": EMERGENCY_THRESHOLD,
        }


@app.get("/status")
def get_status():
    """Quick status check."""
    with lock:
        if data_history:
            latest = data_history[-1]
            return {
                "latest_bpm": latest["recovered"],
                "status": latest["status"],
                "is_recovered": latest["is_recovered"],
                "consecutive_high": consecutive_high,
            }
        return {"status": "NO_DATA"}
