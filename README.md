<p align="center"><img src="https://raw.githubusercontent.com/biswal-prem-5677/vision_site_intelligence/main/assets/banner.svg" alt="Vision Site Intelligence" width="100%"/></p>

# Vision-Driven Site Intelligence

Turn a site camera into live safety and equipment analytics: **who is inside a hazard zone right now, which machines are working or idle, and a defensible log of every incident.** It runs on your own hardware. Video is processed in memory and never stored or uploaded.

![License: MIT](https://img.shields.io/badge/license-MIT-green) ![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-3776AB) ![Streamlit](https://img.shields.io/badge/UI-Streamlit-FF4B4B) ![YOLOv8](https://img.shields.io/badge/detector-YOLOv8-00A6A6)

## What it does

- **Hazard-zone monitoring.** Four configurable zones (crane swing, excavation, restricted personnel, equipment operating). Each worker gets an independent event lifecycle: *entry*, *sustained* (re-alerted every 5 s) and *cleared*. Only people trigger worker violations; vehicles inside a zone do not.
- **Equipment utilisation.** Tracks vehicles and reports active versus idle time and utilisation per asset. An asset is flagged idle after 3 s without movement.
- **Safety score and risk level.** A live risk level (LOW / MODERATE / HIGH) and a session safety score from 0 to 100, both defined exactly below.
- **Event log with export.** Filter by severity, category and free text across the latest 2,000 events, and download the matches as CSV (spreadsheet-formula safe).
- **Optional AI summaries.** Executive summaries via Gemini, sending **only aggregate numbers**, never images. Without an API key it writes rule-based summaries instead.
- **Any video source.** The browser camera (WebRTC), a local webcam, a recorded video file (looped, ideal for demos) or an IP camera over RTSP (via OpenCV).

## What it deliberately does not do

- **No helmet or vest detection.** The stock YOLOv8n model was trained on COCO, which has no PPE classes. The score contains no PPE penalty, and none is shown.
- **Equipment is approximated.** Cars, trucks, buses, motorcycles and bicycles stand in for site machinery. Excavators and cranes need a fine-tuned model (set `SITE_YOLO_MODEL`).
- **One camera, no accounts.** There is no multi-camera view and no login. Put it behind your SSO proxy or VPN (see [deployment](docs/deployment.md)).
- **Motion thresholds are in pixels,** so "idle" depends on resolution and frame rate and should be tuned per camera.

## Quick start

```bash
git clone https://github.com/biswal-prem-5677/vision_site_intelligence.git
cd vision_site_intelligence
python -m venv .venv && source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```

Open the app, choose a source in the sidebar and press **Start Camera**. To demo without a camera, point it at a clip:

```bash
SITE_CAMERA_SOURCE=/path/to/site-video.mp4 streamlit run app.py     # or rtsp://user:pass@192.168.1.20/stream
```

## How the numbers are computed

| Metric | Definition |
|---|---|
| **Worker in zone** | Only objects classed `person` are tested against the zone polygons (ray casting, normalised coordinates). |
| **Current risk** | Workers inside a zone *right now*: 0 gives LOW, 1 MODERATE, 2 or more HIGH. |
| **Session safety score** | 100, minus 15 per high-severity zone **entry** this session, minus 20 while a worker is currently inside a zone, clamped to 0 to 100. Repeated *sustained* alerts for the same worker are not new incidents. |
| **Asset utilisation** | `active / (active + idle)` using **cumulative** seconds for that tracked asset. |
| **Idle flag** | An asset that has not moved for 3 continuous seconds. Cleared as soon as it moves. |
| **Tracking** | A detection continues a track only for the same class with IoU of at least 0.3. Objects are reported after 3 consecutive matches; a lost track keeps its ID for 30 frames and is not drawn as a ghost. |

## Configuration

All settings are optional environment variables (or a `.env` file; see [`.env.example`](.env.example)). Invalid values are ignored with a logged warning, never a crash.

| Variable | Default | Meaning |
|---|---|---|
| `GEMINI_API_KEY` | none | Enables AI summaries. Also read from Streamlit secrets. |
| `SITE_YOLO_MODEL` | `yolov8n.pt` | Any Ultralytics weights file or name. |
| `SITE_CONFIDENCE` / `SITE_IOU` | `0.5` / `0.45` | Detection thresholds (adjustable live in Settings too). |
| `SITE_CAMERA_SOURCE` | webcam 0 | A device index, a video file path, or an `rtsp://` / `http://` URL. |
| `SITE_CAMERA_INDEX` | `0` | Webcam index when no source is set. |
| `SITE_DB_PATH` | `./data/site.db` | SQLite file for the event log. |
| `SITE_EVENT_RETENTION_DAYS` | `30` | Events older than this are pruned at start-up (`0` keeps all). |
| `SITE_ICE_SERVERS` | Google STUN | JSON list of STUN/TURN servers for the browser camera. |

## Privacy and data handling

- **No frames, images or video are written to disk or sent anywhere.** Nothing in the code saves them (verified by searching for every image and video write).
- **Only safety events are stored** (time, type, severity, worker ID, zone, message) in a local SQLite file, pruned after 30 days by default. "Clear All Data" in the sidebar empties it.
- **The only outbound call** is the optional Gemini summary, which receives aggregate counts (workers, events, utilisation, risk), enforced by a test. The browser camera uses WebRTC STUN/TURN for connectivity.
- **Streamlit usage telemetry is switched off** in `.streamlit/config.toml`.

## Deploy

[`docs/deployment.md`](docs/deployment.md) covers Docker, HTTPS (required for browser cameras), TURN servers for firewalled networks, putting authentication in front, retention and backups, and Streamlit Community Cloud.

```bash
docker compose up --build        # http://localhost:8501   (health: /_stcore/health)
```

## Architecture

```text
Camera (browser WebRTC | webcam | file | RTSP)
   -> Detector (YOLOv8)  -> Tracker (class-aware IoU)  -> Safety engine (zones, event lifecycle)
                                                       -> Activity engine (active / idle)
   -> Risk engine (current risk, session score)  -> SQLite events  -> Streamlit UI (9 pages)
```

`app/services` holds the logic and has no Streamlit dependency, so it is fully unit-testable; `app/ui` holds one module per page plus a registry that drives both the sidebar and the router. Details and design decisions: [`docs/architecture.md`](docs/architecture.md).

## Quality and verification

```bash
pip install -r requirements-dev.txt     # everything except PyTorch / Ultralytics
pytest
```

The suite (over 100 tests, about 15 s, no GPU, camera or API key) covers the tracker, zone geometry and event lifecycle, utilisation and idle logic, scoring, the database (retention, migration, safe quoting), event filtering and CSV export, the camera module against real generated video, configuration parsing, the Gemini fallback, and that all nine pages render.

**Not covered by automated tests, and not verified in this repository:** YOLOv8 inference on real footage (tests use a stand-in model), the live WebRTC transport, RTSP against a real IP camera, and the Docker image build. Treat throughput as unmeasured; it depends on your hardware.

## Roadmap

PPE detection with a fine-tuned model, multi-camera support, authentication, ONNX / TensorRT inference, and per-camera calibration of motion thresholds.

---

Built by [Priyabrata Biswal](https://github.com/biswal-prem-5677) &middot; [MIT License](LICENSE) &middot; [Changelog](CHANGELOG.md)
