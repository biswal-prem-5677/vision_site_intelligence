<p align="center"><img src="https://raw.githubusercontent.com/biswal-prem-5677/vision_site_intelligence/main/assets/banner.svg" alt="Vision Site Intelligence" width="100%"/></p>

# Vision-Driven Site Intelligence

**Equipment Utilisation & Safety Monitoring — Industrial Computer-Vision Command Center**

A unified computer vision platform that transforms camera feeds (webcam, WebRTC browser camera, or video clips) into actionable operational intelligence. It automatically detects and tracks workers, monitors multi-zone safety boundaries (`Crane Swing Area`, `Excavation Zone`, `Restricted Personnel Area`, `Equipment Operating Area`), provides a visual polygon zone editor, estimates visual asset activity, logs safety events, and generates executive AI reports.

---

## Technical Stack & Architecture

- **Core Framework**: Python 3.10+, Streamlit 1.30+
- **Computer Vision**: Ultralytics YOLOv8n (`yolov8n.pt`)
- **Object Tracking**: IoU tracker (class-aware matching, confirmation streak, centroid-based motion)
- **Remote Camera Access**: `streamlit-webrtc` with Google STUN server (`stun:stun.l.google.com:19302`)
- **Safety Engine**: Ray-Casting Multi-Zone Point-in-Polygon Engine
- **Analytics & Visuals**: Plotly Express & Custom Industrial Dark Theme CSS (`#090d12`)
- **Database & Persistence**: SQLite3 (`data/site.db`)
- **Executive AI Reports**: Gemini 2.0 Flash with automatic rule-based fallback

---

## System Architecture

```
                                GLOBAL APPLICATION SHELL
                                           │
                    ┌──────────────────────┴──────────────────────┐
                    │                                             │
         Persistent WebRTC Transport                     Global Camera Runtime
                    │                                             │
             YOLOv8n Detector                              Centroid Tracker
                    │                                             │
       Multi-Zone Safety Engine                         Activity & Utilisation Engine
  (Crane Swing, Excavation, Restricted)                 (Active / Idle Classification)
                    │                                             │
                    └──────────────────────┬──────────────────────┘
                                           │
                             Industrial Command Center UI
                 (Dashboard, Live Monitor, Safety Zones, Analytics, AI Reports)
```

---

## How the numbers are computed

| Metric | Definition |
|---|---|
| **Worker in zone** | Only objects classed `person` are checked against safety zones. Vehicles and equipment are expected on site and are never reported as worker violations. |
| **Current risk** | From the number of workers inside a zone *right now*: 0 gives LOW, 1 gives MODERATE, 2 or more gives HIGH. |
| **Session safety score** | 100 minus 15 for every high-severity zone **entry** this session, minus 20 while a worker is currently inside a zone, clamped to 0–100. Repeated "sustained" alerts for the same worker are not new incidents. |
| **Asset utilisation** | `active_time / (active_time + idle_time)`, where both are **cumulative** seconds for that tracked asset. |
| **Idle flag** | Raised when an asset has not moved for 3 continuous seconds, and cleared as soon as it moves. |
| **Tracking** | A detection continues a track only if it has the same class and IoU of at least 0.3. Objects are reported after 3 consecutive matches, and lost tracks keep their ID for up to 30 frames without being drawn as ghosts. |

## Core Capabilities & Honest Limitations

1. **Global Camera Runtime**: Camera session is maintained as a single global application resource. Navigating between pages never restarts the WebRTC stream, resets tracker IDs, or reloads models.
2. **Multi-Zone Safety System**: Evaluates 4 categorized Safety Zones simultaneously with independent event lifecycles (`ENTRY` $\rightarrow$ `SUSTAINED` $\rightarrow$ `CLEARED`).
3. **Interactive Visual Zone Editor**: Dedicated **Safety Zones** page allows visual boundary editing over a live camera preview canvas.
4. **Detected Assets (COCO Proxies)**: Equipment tracking uses COCO vehicle classes (`Car`, `Truck`, `Bus`, `Motorcycle`, `Bicycle`) as visual proxies for heavy machinery. Visual activity and idle duration are computed directly from motion.
5. **PPE Detection Disclaimer**: Standard YOLOv8n COCO models detect person bounding boxes. Construction PPE compliance (helmets/vests) requires fine-tuned construction dataset weights; the interface honestly indicates `PPE DETECTION: Not configured` rather than faking compliance metrics.
6. **Motion thresholds are in pixels.** Movement is measured in pixels per processed frame, so the active/idle threshold depends on camera resolution and frame rate and should be tuned per camera.

---

## Local Development & Setup

```bash
# 1. Clone repository
git clone https://github.com/biswal-prem-5677/vision_site_intelligence.git
cd vision_site_intelligence

# 2. Create virtual environment
python -m venv .venv

# Windows activation:
.venv\Scripts\activate
# Mac/Linux activation:
# source .venv/bin/activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. (Optional) Set Gemini API Key
cp .env.example .env
# Edit .env and set GEMINI_API_KEY=your_key_here

# 5. Run application locally
streamlit run app.py
```

---

## Tests

```bash
pip install -r requirements-dev.txt
pytest
```

`requirements-dev.txt` installs everything except `ultralytics` and PyTorch. The 79 tests run in about 15 seconds and need no GPU, camera or API key. They cover the tracker, safety zones and event lifecycle, utilisation and idle logic, risk scoring, the SQLite layer, Gemini fallback behaviour, config sanity, YOLO output parsing (using a stand-in for `ultralytics`) and a render check for every Streamlit page. Real YOLOv8 inference is not exercised in the test suite.

---

## Project Structure

```text
vision_site_intelligence/
├── app.py                    # Streamlit UI (9 pages)
├── app/
│   ├── config.py             # thresholds, zones, DB path (override with SITE_DB_PATH)
│   ├── schemas.py            # Detection, TrackedObject, SafetyEvent
│   ├── database.py           # SQLite persistence
│   └── services/             # detector, tracker, safety, activity, risk, gemini, webrtc
├── tests/                    # 79 tests
├── docs/                     # architecture, deployment, verification notes
├── requirements.txt / requirements-dev.txt
└── yolov8n.pt                # YOLOv8n weights
```

---

## Cloud Deployment (Streamlit Community Cloud)

1. Push repository to GitHub.
2. Go to [share.streamlit.io](https://share.streamlit.io) and create a **New App**.
3. Select repository `biswal-prem-5677/vision_site_intelligence`, set branch to `main`, main file to `app.py`.
4. Add `GEMINI_API_KEY` under **Secrets** if available.
5. Click **Deploy!**

Detailed deployment notes are available in [docs/deployment.md](docs/deployment.md).

---

## Camera Privacy Notice
> 🔒 **Camera Privacy**: Camera frames are processed in-memory for real-time computer vision inference. Raw camera video is not recorded or stored by the application.
