import asyncio
import json
from typing import Any

from starlette.websockets import WebSocket


class NotificationManager:
    def __init__(self):
        self._connections: dict[WebSocket, dict[str, Any]] = {}
        self._lock = asyncio.Lock()

    async def connect(self, websocket: WebSocket, meta: dict | None = None):
        await websocket.accept()
        async with self._lock:
            self._connections[websocket] = meta or {}

    async def disconnect(self, websocket: WebSocket):
        async with self._lock:
            self._connections.pop(websocket, None)

    async def update_meta_for_username(self, username: str, new_meta: dict[str, Any]) -> int:
        updated = 0
        async with self._lock:
            for meta in self._connections.values():
                try:
                    if meta.get("username") == username:
                        meta.update(new_meta)
                        updated += 1
                except Exception:
                    continue

        return updated

    async def broadcast(self, event: dict):
        message = json.dumps(event)
        to_remove: list[WebSocket] = []
        async with self._lock:
            items = list(self._connections.items())

        target_team = event.get("team")

        for ws, meta in items:
            if target_team is not None and meta.get("team") != target_team:
                continue

            try:
                await ws.send_text(message)
            except Exception:
                to_remove.append(ws)

        if to_remove:
            async with self._lock:
                for ws in to_remove:
                    self._connections.pop(ws, None)


manager = NotificationManager()
