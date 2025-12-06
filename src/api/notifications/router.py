import json
import logging

from fastapi import APIRouter, WebSocket, WebSocketDisconnect

from core.settings import settings

from .broadcaster import manager

router = APIRouter(prefix="/notifications")

_logger = logging.getLogger("uvicorn")


@router.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    team = None
    username = None
    try:
        sid = websocket.cookies.get(settings.session_cookie_name)
        redis = getattr(websocket.app.state, "redis", None)
        if sid and redis is not None:
            raw = await redis.get(f"sess:{sid}")
            if raw:
                try:
                    sess = json.loads(raw)
                    team = sess.get("team")
                    username = sess.get("username")
                except Exception:
                    pass
    except Exception:
        pass

    await manager.connect(websocket, meta={"team": team, "username": username})
    try:
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        await manager.disconnect(websocket)
    except Exception as exc:
        _logger.exception("Unexpected error in websocket handler: %s", exc)
        await manager.disconnect(websocket)
