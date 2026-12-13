# Changelog

## 2.0.0

### Fixed
- Vehicles inside a zone were reported as **worker** violations and lowered the safety score. Only people are checked now.
- **Utilisation was inflated:** idle time reset whenever equipment moved, so 100 s idle plus 1 s moving read as 100% utilised. Idle time is now cumulative.
- The tracker could hand a person's track to a car, returned ghost objects for lost tracks and let one-frame false positives through. Matching is now class-aware and by best overlap, with a confirmation streak.
- The session score counted every repeated "sustained" alert as a new incident (35 s in a zone scored 0). Only distinct zone entries count.
- The Events "Type" filter did nothing, and search only covered the newest N rows. Filters now work across the full history.
- The database path depended on the working directory.
- A broken `file:///c:/...` link in the README.

### Added
- Event CSV export (formula-injection safe), event categories and event retention (`SITE_EVENT_RETENTION_DAYS`).
- Environment configuration with validation, and `SITE_CAMERA_SOURCE` for video files and RTSP streams (with reconnect).
- Configurable ICE/TURN servers for firewalled networks.
- Docker image, compose file and health check; deployment, architecture and requirements documents.
- Over 100 automated tests, including page-render tests for all nine pages.

### Changed
- `app.py` shrank from 1,345 lines to about 50; start-up work (database init and pruning) now runs once per process instead of on every Streamlit rerun; the UI is one module per page behind a registry.
- Streamlit telemetry is off by default.

### Removed
- Write-only persistence (a detections table and per-frame asset-metric writes that nothing read).
- Placeholder PPE penalties, unused risk bands, dead schema fields, dead session keys, unused imports, the unused `scratch/` scripts and the hackathon checklists.
