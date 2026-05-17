# 🏥 Robust Real-Time Heart Rate Monitoring System

> **Ensuring Continuity through Data Loss Recovery & Emergency Detection Mechanisms**
> 
> *A full-stack project demonstrating how to handle network instability and data loss in wearable healthcare environments.*
> 
> **Author:** 김영준 (2024270680)  
> **Course:** Health / Wearable Computing

---

## 🌟 Key Features
* **Resilient Architecture**: Reconstructed missing heart rate data (BPM) during a simulated **15% packet loss** using an $O(1)$ Moving Average Recovery algorithm.
* **Real-Time Data Pipeline**: Seamless end-to-end flow from Edge Node (`generator.py`) to Central Node (`server.py`) and Frontend Dashboard (`dashboard.html`) with sub-second latency.
* **Smart Alert Logic**: 3-level decision engine (Normal, Warning, Emergency) with validation logic (sustained threshold for 5 seconds) to eliminate false alarms (alarm fatigue).

---

## 🛠️ System Architecture
```text
[Edge Node (generator.py)] ---> (15% Packet Drop + Jitter) ---> [Central Node (server.py)] ---> [Web Dashboard (dashboard.html)]
 (BPM Generation & POST)                                         - Moving Average Recovery       - Real-time Chart.js
                                                                 - 3-Level Alert Engine          - Dynamic Thresholds
```

---

## 🚀 Quick Start

### Prerequisites
* Python 3.8 or higher

### Installation & Run (Windows)
1. Clone the repository:
   ```bash
   git clone https://github.com/jimmy5946-ux/ICT_Project.git
   python -m venv venv
   ./venv/Scripts/activates
   pip install -r requirements.txt

   ```

2. Run the system using the batch script:
   ```
   bash

   run_all.bat
   ```
   *This will automatically set up the virtual environment, install dependencies, and run both the Edge (`generator.py`) and Central (`server.py`) nodes in separate terminals.*

3. Open the Dashboard:
   Double-click `dashboard.html` to open it in your web browser.

---

## 📊 Technical Stack & RQ Coverage
* **Backend**: Python 3.x, FastAPI, Uvicorn (Asynchronous server for RQ3)
* **Frontend**: HTML5, Tailwind CSS, Chart.js (Live BPM chart for RQ6)
* **Simulation**: Random drop injection (15% loss), Latency jitter (0-0.5s) (RQ2)
* **Intelligence**: Moving Average gap reconstruction (RQ4)
* **Decision-Making**: NORMAL / WARNING / EMERGENCY state machine (RQ5)
