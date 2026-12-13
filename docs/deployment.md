# Deployment guide

## 1. Local

```bash
pip install -r requirements.txt && streamlit run app.py
```

## 2. Docker

```bash
cp .env.example .env        # optional
docker compose up --build   # http://localhost:8501
```

The image is CPU-only, runs as a non-root user, keeps the event database in a named volume (`site-data`) and defines a health check on `/_stcore/health`. For a GPU host, replace the `torch` line in the `Dockerfile` with the matching CUDA wheel from pytorch.org. The Dockerfile has not been built in the project's own test environment, so run a first build and smoke test on your side.

## 3. HTTPS is required for the browser camera

Browsers only allow camera access on `https://` pages (and `localhost`). Put a reverse proxy in front, and make sure it **forwards WebSockets**, which Streamlit needs. With Caddy this is one block:

```caddyfile
site.example.com {
    reverse_proxy localhost:8501
}
```

## 4. Networks with firewalls: add a TURN server

The default configuration uses Google's public STUN servers, which only work on open networks. Behind corporate NAT or a strict firewall the browser camera will connect and then show no video. Run a TURN server (for example coturn) and configure it:

```bash
SITE_ICE_SERVERS='[{"urls": ["turn:turn.example.com:3478"], "username": "user", "credential": "secret"}]'
```

An invalid value is ignored (with a logged warning) and the default STUN servers are used.

## 5. Authentication

The app has no login. Do not expose it to the internet as is. Put it behind one of: your identity-aware proxy (for example oauth2-proxy with your SSO), a VPN, or at minimum HTTP basic auth at the reverse proxy.

## 6. IP cameras and recorded video

Set `SITE_CAMERA_SOURCE` to an RTSP/HTTP URL or a video file and pick **Local Camera / Video File / Stream** in the sidebar. Network streams are re-opened once if they drop; video files loop.

## 7. Data, retention and backups

Events live in one SQLite file (`SITE_DB_PATH`, default `data/site.db`). Retention defaults to 30 days (`SITE_EVENT_RETENTION_DAYS`, `0` keeps everything). Back up the file or the Docker volume like any database. The Events page exports filtered history to CSV.

## 8. Streamlit Community Cloud

1. Push the repository to GitHub and choose **New app** at share.streamlit.io, with `app.py` as the entry point.
2. Under **Advanced settings > Secrets** add `GEMINI_API_KEY = "..."` (optional).
3. Deploy.

The free tier has limited memory, and PyTorch plus YOLO is heavy, so expect slow cold starts and possible memory limits. For production use a container or VM. Camera access works because Cloud serves HTTPS, but the default STUN-only configuration will not traverse strict firewalls.

## 9. Operations

- **Health check:** `GET /_stcore/health` returns `ok`.
- **Logs:** standard output; pruning, configuration warnings and camera failures are logged.
- **Upgrades:** the database migrates in place on start-up.
- **Sizing:** inference runs on CPU, with throughput that depends on your hardware. It has not been benchmarked in this repository, so measure on your own machine before committing to a camera count.
