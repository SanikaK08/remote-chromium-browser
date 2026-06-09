# Browser Remote MVP

Overview: small MVP that runs a headless Chromium in Docker (Playwright), streams periodic screenshots to a FastAPI backend, and relays user mouse/keyboard events back to the browser.

Quick start (local machine with Docker):

1. Backend setup

```bash
python -m venv .venv
source .venv/Scripts/activate  # on Windows: .venv\Scripts\activate
pip install -r backend/requirements.txt
cd backend
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

2. Build container image

```bash
cd container
docker build -t browser-instance:latest .
```

3. Open the frontend

Visit http://localhost:8000 in your browser and click "Start Browser".

Notes:
- The Docker container connects back to the host using `host.docker.internal`. On Linux you may need to adjust `BACKEND_WS_URL` in `backend/docker_manager.py`.
- This is an MVP: uses screenshot polling (every 0.5s). For production consider WebRTC for real-time streaming.
