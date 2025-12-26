from typing import List
from fastapi import WebSocket
from fastapi.encoders import jsonable_encoder


class ConnectionManager:
    def __init__(self) -> None:
        self.active: List[WebSocket] = []

    async def connect(self, ws: WebSocket) -> None:
        await ws.accept()
        self.active.append(ws)

    async def handle(self, data: str, ws: WebSocket):
        if data == "ping":
            await ws.send_text("pong")
        else:
            await ws.send_text(data)

    def disconnect(self, ws: WebSocket) -> None:
        if ws in self.active:
            self.active.remove(ws)

    async def broadcast(self, message: dict) -> None:
        data = jsonable_encoder(message)
        for ws in list(self.active):
            try:
                await ws.send_json(data)
            except Exception as e:
                print("[WS] send error:", repr(e))
                self.disconnect(ws)


manager = ConnectionManager()
