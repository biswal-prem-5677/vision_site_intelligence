# Architecture

## Layers

| Layer | Path | Depends on Streamlit? | Responsibility |
|---|---|---|---|
| Services | `app/services/` | No (except the WebRTC adapter) | Detection, tracking, zone safety, activity, risk, camera, AI summaries, event filtering |
| Persistence | `app/database.py` | No | SQLite event log, retention, migration |
| Configuration | `app/config.py` | No | Constants, zones, validated environment overrides |
| UI | `app/ui/` | Yes | Theme, session state, shell, one module per page |
| Entry point | `app.py` | Yes | Wires the above together in about 40 lines |

A test enforces that services never import the UI.

## Per-frame data flow

1. A frame arrives from the browser (WebRTC) or from a local source (webcam, file, RTSP).
2. `Detector` runs YOLOv8 and returns `Detection` objects (class, confidence, box).
3. `SimpleTracker` assigns stable IDs. Matching is class-aware and globally greedy by IoU; a track is reported after 3 consecutive matches and only on frames where it was actually seen.
4. `update_activity` accumulates active/idle seconds for equipment tracks. `idle_time` is cumulative (for utilisation) and `idle_streak` is the current continuous spell (for the IDLE flag).
5. `check_safety` tests each **person** against every enabled zone and emits `zone_entry_*`, `zone_sustained_*` and `zone_cleared_*` events. Events are written to SQLite.
6. `calculate_safety_score` turns the number of workers currently in a zone and the number of high-severity entries into a risk level and a session score.
7. The UI renders from session state.

The browser path runs steps 2 to 6 inside `WebRTCVideoProcessor.recv` on the streamer's thread, guarded by a lock, and the UI mirrors its metrics each rerun. The local path runs the same steps in `app/ui/pipeline.py`, rate-limited to 15 FPS.

## Persistence

Only the `events` table exists. Nothing else is stored: no frames, no detections, no per-asset history. Old databases are migrated in place, and events older than `SITE_EVENT_RETENTION_DAYS` are pruned at start-up.

## Design decisions

- **People and equipment are separate concerns.** Zones are about workers; a truck in the equipment area is normal. Mixing them produced false violations in the first version.
- **Cumulative versus streak timers.** Utilisation needs history; idle detection needs the current spell. They are different numbers and now have different fields.
- **A page registry** (`app/ui/pages/__init__.py`) is the single source for navigation and routing, so a page cannot exist in one and be missing from the other.
- **Configuration never crashes the app.** Invalid environment values fall back to defaults with a log line.
- **Privacy by construction.** Nothing writes frames, so there is nothing to leak or purge.

## Extending it

- **A different detector:** point `SITE_YOLO_MODEL` at fine-tuned weights, and add its class names to `EQUIPMENT_CLASSES` or treat a new class as PPE in `safety_engine`.
- **New zone rules:** zones are plain dictionaries in `config.SAFETY_ZONES` (normalised polygon, severity, enabled flag).
- **New page:** add a module with a `render_*` function and one line in the registry.
