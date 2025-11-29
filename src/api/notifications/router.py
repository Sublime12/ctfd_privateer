import logging

from fastapi import APIRouter, WebSocket, WebSocketDisconnect

from .broadcaster import manager

router = APIRouter(prefix="/notifications")

_logger = logging.getLogger("uvicorn")


@router.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await manager.connect(websocket)
    try:
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        await manager.disconnect(websocket)
    except Exception as exc:
        _logger.exception("Unexpected error in websocket handler: %s", exc)
        await manager.disconnect(websocket)
