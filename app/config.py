import json
import logging
import os
from pathlib import Path

log = logging.getLogger(__name__)
PROJECT_ROOT = Path(__file__).resolve().parent.parent


def _env_number(name: str, default, lo, hi, cast=float):
    """Read a numeric setting from the environment; fall back to ``default`` (and say so) if it is invalid."""
    raw = os.environ.get(name, "").strip()
    if not raw:
        return default
    try:
        value = cast(raw)
    except ValueError:
        log.warning("%s=%r is not a valid %s; using %s", name, raw, cast.__name__, default)
        return default
    if not lo <= value <= hi:
        log.warning("%s=%r is outside [%s, %s]; using %s", name, raw, lo, hi, default)
        return default
    return value


# YOLO model
YOLO_MODEL = os.environ.get("SITE_YOLO_MODEL", "").strip() or "yolov8n.pt"
CONFIDENCE_THRESHOLD = _env_number("SITE_CONFIDENCE", 0.5, 0.05, 0.95)
IOU_THRESHOLD = _env_number("SITE_IOU", 0.45, 0.1, 0.9)

# Equipment proxy classes (COCO class names)
EQUIPMENT_CLASSES = {"car", "truck", "bus", "motorcycle", "bicycle"}

# Tracking
TRACKER_MAX_AGE = 30
TRACKER_INIT_HIT_STREAK = 3  # consecutive matches before a track is reported
TRACKER_IOU_MATCH = 0.3      # minimum IoU to match a detection to an existing track

# Camera
CAMERA_INDEX = _env_number("SITE_CAMERA_INDEX", 0, 0, 20, int)


def parse_camera_source(raw: str):
    """SITE_CAMERA_SOURCE: a device index ("1"), a video file path, or a stream URL (rtsp://, http://)."""
    raw = raw.strip()
    if not raw:
        return CAMERA_INDEX
    return int(raw) if raw.isdigit() else raw


CAMERA_SOURCE = parse_camera_source(os.environ.get("SITE_CAMERA_SOURCE", ""))
FRAME_WIDTH = 1280
FRAME_HEIGHT = 720
FPS_TARGET = 30
PROCESS_FPS = 15  # Target inference FPS

# Danger zone (legacy fallback)
DANGER_ZONE_POLYGON = [
    (0.3, 0.2),
    (0.7, 0.2),
    (0.7, 0.5),
    (0.3, 0.5),
]

# Categorized Safety Zones
SAFETY_ZONES = [
    {
        "id": "crane_swing",
        "name": "Crane Swing Area",
        "color_bgr": (0, 0, 255),        # Red
        "color_hex": "#ef4444",
        "icon": "🔴",
        "severity": "HIGH",
        "enabled": True,
        "polygon": [(0.1, 0.1), (0.45, 0.1), (0.45, 0.45), (0.1, 0.45)],
    },
    {
        "id": "excavation",
        "name": "Excavation Zone",
        "color_bgr": (0, 140, 255),      # Orange
        "color_hex": "#f97316",
        "icon": "🟠",
        "severity": "HIGH",
        "enabled": True,
        "polygon": [(0.55, 0.1), (0.9, 0.1), (0.9, 0.45), (0.55, 0.45)],
    },
    {
        "id": "restricted_personnel",
        "name": "Restricted Personnel Area",
        "color_bgr": (0, 0, 200),        # Deep Red
        "color_hex": "#dc2626",
        "icon": "🔴",
        "severity": "HIGH",
        "enabled": True,
        "polygon": [(0.3, 0.55), (0.7, 0.55), (0.7, 0.9), (0.3, 0.9)],
    },
    {
        "id": "equipment_operating",
        "name": "Equipment Operating Area",
        "color_bgr": (0, 230, 255),      # Yellow
        "color_hex": "#eab308",
        "icon": "🟡",
        "severity": "MEDIUM",
        "enabled": True,
        "polygon": [(0.05, 0.55), (0.25, 0.55), (0.25, 0.9), (0.05, 0.9)],
    },
]

# Activity detection
MOVEMENT_THRESHOLD = 15.0  # pixels per frame
IDLE_TIME_THRESHOLD = 3.0  # seconds before marking idle

# Safety scoring (bounded 0-100). Session score = base - incidents * SESSION_INCIDENT_PENALTY,
# minus PENALTY_DANGER_ZONE while a worker is currently inside a zone.
SAFETY_BASE_SCORE = 100
PENALTY_DANGER_ZONE = 20
SESSION_INCIDENT_PENALTY = 15  # per high-severity zone entry in the session

# Event lifecycle cooldowns
SUSTAINED_VIOLATION_INTERVAL = 5.0  # Seconds between sustained violation alerts

# WebRTC. Google's public STUN servers work on open networks; behind a corporate firewall set
# SITE_ICE_SERVERS to a JSON list that includes your TURN server, e.g.
# [{"urls": ["turn:turn.example.com:3478"], "username": "u", "credential": "p"}]
DEFAULT_ICE_SERVERS = [{"urls": ["stun:stun.l.google.com:19302"]}, {"urls": ["stun:stun1.l.google.com:19302"]}]


def parse_ice_servers(raw: str) -> list:
    if not raw.strip():
        return DEFAULT_ICE_SERVERS
    try:
        servers = json.loads(raw)
    except json.JSONDecodeError:
        servers = None

    def valid(entry) -> bool:
        urls = entry.get("urls") if isinstance(entry, dict) else None
        return isinstance(urls, str) or (isinstance(urls, list) and bool(urls) and all(isinstance(u, str) for u in urls))

    if not (isinstance(servers, list) and servers and all(valid(e) for e in servers)):
        log.warning("SITE_ICE_SERVERS is not a JSON list of {\"urls\": ...} objects; using the default STUN servers")
        return DEFAULT_ICE_SERVERS
    return servers


ICE_SERVERS = parse_ice_servers(os.environ.get("SITE_ICE_SERVERS", ""))

# Database. Only safety events are stored (never frames or detections); older events are pruned.
EVENT_RETENTION_DAYS = _env_number("SITE_EVENT_RETENTION_DAYS", 30, 0, 3650, int)  # 0 keeps everything
# Anchored to the project root (not the working directory); override with SITE_DB_PATH.
DB_PATH = os.environ.get("SITE_DB_PATH", str(PROJECT_ROOT / "data" / "site.db"))

# Gemini
GEMINI_MODEL = "gemini-2.0-flash"
