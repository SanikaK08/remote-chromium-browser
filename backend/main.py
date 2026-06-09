import uuid
import json
from fastapi import FastAPI, WebSocket, WebSocketDisconnect, Request
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles

from docker_manager import DockerManager
from session_manager import SessionManager

app = FastAPI()
app.mount("/static", StaticFiles(directory="static"), name="static")

docker_manager = DockerManager()
session_manager = SessionManager()


@app.post("/browser/start")
async def start_browser():
    session_id = uuid.uuid4().hex
    container_id = docker_manager.start_container(session_id)
    session_manager.create_session(session_id, container_id)
    return {"session_id": session_id}


@app.post("/browser/stop")
async def stop_browser(request: Request):
    body = await request.json()
    session_id = body.get("session_id")
    if not session_id:
        return JSONResponse({"error": "session_id required"}, status_code=400)
    container_id = session_manager.get_container_id(session_id)
    if container_id:
        docker_manager.stop_container(container_id)
    session_manager.delete_session(session_id)
    return {"stopped": True}


@app.get("/")
async def index():
    with open("static/index.html", "r", encoding="utf-8") as f:
        return HTMLResponse(f.read())


@app.websocket("/ws/frontend/{session_id}")
async def ws_frontend(websocket: WebSocket, session_id: str):
    await websocket.accept()
    session_manager.register_frontend(session_id, websocket)
    try:
        while True:
            data = await websocket.receive_text()
            # forward to container
            await session_manager.forward_to_container(session_id, data)
    except WebSocketDisconnect:
        session_manager.unregister_frontend(session_id)


@app.websocket("/ws/container/{session_id}")
async def ws_container(websocket: WebSocket, session_id: str):
    await websocket.accept()
    session_manager.register_container(session_id, websocket)
    try:
        while True:
            msg = await websocket.receive_text()
            # forward to frontend
            await session_manager.forward_to_frontend(session_id, msg)
    except WebSocketDisconnect:
        session_manager.unregister_container(session_id)
