from fastapi import APIRouter, WebSocket, WebSocketDisconnect

from .broadcaster import manager

router = APIRouter(prefix="/notifications")


@router.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await manager.connect(websocket)
    try:
        while True:
            # Keep the connection alive; clients aren't required to send data
            await websocket.receive_text()
    except WebSocketDisconnect:
        await manager.disconnect(websocket)
    except Exception:
        await manager.disconnect(websocket)
