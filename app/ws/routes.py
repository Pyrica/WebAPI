from __future__ import annotations

from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from app.ws.manager import manager


def register_ws(app: FastAPI) -> None:
    @app.websocket("/ws/items")
    async def ws_items(websocket: WebSocket):
        await manager.connect(websocket)

        await websocket.send_json({"event": "ws_connected"})

        try:
            while True:
                data = await websocket.receive_text()
                await manager.handle(data, websocket)
        except WebSocketDisconnect:
            manager.disconnect(websocket)
        except Exception as e:
            manager.disconnect(websocket)
