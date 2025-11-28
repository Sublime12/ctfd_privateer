import asyncio
import json
from typing import Set

from starlette.websockets import WebSocket


class NotificationManager:
    def __init__(self):
        self._connections: Set[WebSocket] = set()
        self._lock = asyncio.Lock()

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        async with self._lock:
            self._connections.add(websocket)

    async def disconnect(self, websocket: WebSocket):
        async with self._lock:
            self._connections.discard(websocket)

    async def broadcast(self, event: dict):
        message = json.dumps(event)
        to_remove = []
        async with self._lock:
            conns = list(self._connections)

        for ws in conns:
            try:
                await ws.send_text(message)
            except Exception:
                # schedule removal of broken connections
                to_remove.append(ws)

        if to_remove:
            async with self._lock:
                for ws in to_remove:
                    self._connections.discard(ws)


manager = NotificationManager()
