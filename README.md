# Remote Chromium Browser  — MVP

Lightweight MVP that runs a Playwright-controlled Chromium inside a Docker container, streams periodic screenshots to a FastAPI backend, and relays user mouse/keyboard events from a React frontend back to the remote browser.

Contents
- `backend/` — FastAPI server, Docker integration and WebSocket endpoints
- `container/` — Playwright runner and Dockerfile used to start Chromium
- `frontend/` — Vite + React frontend (dev server)

Prerequisites
- Python 3.9+ and `pip`
- Docker Desktop (or another Docker engine)
- Node.js 16+ and `npm`

Quick start (Windows PowerShell)

1) Start the backend

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r backend/requirements.txt
cd backend
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

2) Build the browser container image (in a separate terminal)

```powershell
cd container
docker build -t browser-instance:latest .
```

3) Run the React frontend (dev)

```powershell
cd frontend
npm install
npm run dev
# open http://localhost:5173
```

4) Use the app
- Open the frontend URL, click `Start` to create a session, then `Go` to navigate.

Stopping a session
- Use the frontend `Stop` button or POST to the backend:

```powershell
Invoke-RestMethod -Uri http://127.0.0.1:8000/browser/stop -Method Post -Body '{"session_id":"<SESSION_ID>"}' -ContentType 'application/json'
```

Notes & troubleshooting
- Docker connectivity: backend uses the Docker SDK. Ensure Docker Desktop is running. If the server fails to import Docker on startup, start Docker and restart the backend.
- host.docker.internal: containers connect back to the host using `host.docker.internal`. On some Linux setups you may need to use the host IP instead — edit `backend/docker_manager.py`.
- Playwright & browser binaries: the container uses the Playwright base image and installs the Python package. If you change versions, rebuild the container.
- Bot detection / reCAPTCHA: the runner includes basic stealth measures (UA, navigator overrides, small mouse movements). If you still hit CAPTCHAs, consider:
	- Using a residential/rotating proxy (pass proxy config through `DockerManager` and `browser_runner.py`)
	- Running the browser in headful mode and using a persistent user profile
	- Slowing requests and humanizing interactions

Files to inspect
- `backend/main.py` — API endpoints and WebSocket routes
- `backend/docker_manager.py` — builds/starts/stops browser containers
- `container/browser_runner.py` — Playwright runner and screenshot streamer
- `frontend/src` — React UI components

Development tips
- To serve the production build from the backend: run `npm run build` in `frontend`, copy the `dist` output into `backend/static` (or configure FastAPI to serve the build output).

License & disclaimers
- This project is an educational MVP. Do not use it to automate requests that violate terms of service. Use proxies and real user profiles responsibly.
