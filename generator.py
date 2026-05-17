"""
generator.py - Heart Rate Data Generator (Edge Node)
Simulates a smartwatch generating BPM data with intentional network constraints:
  - 15% packet drop (simulates Bluetooth/signal interference)
  - Random latency via time.sleep (simulates unstable Bluetooth pairing)
"""

import requests
import random
import time
import math

SERVER_URL = "http://localhost:8000/data"

def generate_bpm(t: float) -> float:
    """
    Generates a realistic synthetic BPM signal.
    Base: 75 BPM with sinusoidal variation + random noise.
    Occasionally spikes to simulate cardiac events.
    """
    base = 75 + 10 * math.sin(t / 10)  # slow oscillation
    noise = random.gauss(0, 2)          # sensor noise

    # ~5% chance of a cardiac spike event
    if random.random() < 0.05:
        spike = random.uniform(30, 60)
    else:
        spike = 0

    bpm = base + noise + spike
    return round(max(40, min(220, bpm)), 2)  # clamp to physiological range


def send_with_constraints(bpm: float, t: float):
    """
    Sends BPM to the server with intentional constraints:
      - 15% packet drop
      - Random latency between 0.0 ~ 0.5 seconds
    """
    # RQ2: Intentional latency constraint
    latency = random.uniform(0.0, 0.5)
    time.sleep(latency)

    # RQ2: Intentional packet drop constraint (15%)
    if random.random() < 0.15:
        print(f"[t={t:.1f}s] ⚠️  PACKET DROPPED  (BPM would have been {bpm})")
        return

    try:
        payload = {"timestamp": t, "bpm": bpm}
        response = requests.post(SERVER_URL, json=payload, timeout=3)
        if response.status_code == 200:
            print(f"[t={t:.1f}s] ✅ Sent BPM={bpm}  latency={latency:.2f}s")
        else:
            print(f"[t={t:.1f}s] ❌ Server error: {response.status_code}")
    except requests.exceptions.ConnectionError:
        print(f"[t={t:.1f}s] ❌ Cannot connect to server. Is server.py running?")
    except Exception as e:
        print(f"[t={t:.1f}s] ❌ Error: {e}")


def main():
    print("=" * 55)
    print("  Heart Rate Generator (Edge Node) — Started")
    print("  Constraints: 15% packet drop | 0~0.5s latency")
    print("=" * 55)

    t = 0.0
    interval = 1.0  # send every 1 second

    while True:
        bpm = generate_bpm(t)
        send_with_constraints(bpm, t)
        t += interval
        time.sleep(max(0, interval - 0.5))  # approximate 1s cadence


if __name__ == "__main__":
    main()
