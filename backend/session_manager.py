import asyncio
import json
from typing import Optional

class SessionManager:
    def __init__(self):
        self.sessions = {}  # session_id -> {container_ws, frontend_ws, container_id}
        self.lock = asyncio.Lock()

    def create_session(self, session_id: str, container_id: Optional[str] = None):
        self.sessions[session_id] = {
            "container_ws": None,
            "frontend_ws": None,
            "container_id": container_id,
        }

    def delete_session(self, session_id: str):
        if session_id in self.sessions:
            del self.sessions[session_id]

    def set_container_id(self, session_id: str, container_id: str):
        if session_id in self.sessions:
            self.sessions[session_id]["container_id"] = container_id

    def get_container_id(self, session_id: str):
        return self.sessions.get(session_id, {}).get("container_id")

    def register_frontend(self, session_id: str, websocket):
        if session_id not in self.sessions:
            self.create_session(session_id)
        self.sessions[session_id]["frontend_ws"] = websocket

    def unregister_frontend(self, session_id: str):
        if session_id in self.sessions:
            self.sessions[session_id]["frontend_ws"] = None

    def register_container(self, session_id: str, websocket):
        if session_id not in self.sessions:
            self.create_session(session_id)
        self.sessions[session_id]["container_ws"] = websocket

    def unregister_container(self, session_id: str):
        if session_id in self.sessions:
            self.sessions[session_id]["container_ws"] = None

    async def forward_to_container(self, session_id: str, message: str):
        s = self.sessions.get(session_id)
        if not s:
            return
        ws = s.get("container_ws")
        if ws:
            await ws.send_text(message)

    async def forward_to_frontend(self, session_id: str, message: str):
        s = self.sessions.get(session_id)
        if not s:
            return
        ws = s.get("frontend_ws")
        if ws:
            await ws.send_text(message)
