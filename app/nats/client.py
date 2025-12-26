from __future__ import annotations
import json
import nats
from fastapi.encoders import jsonable_encoder
from app.config import NATS_URL, NATS_SUBJECT
from app.ws.manager import manager


connection = None
is_connected = False


async def connect_nats() -> bool:
    global connection, is_connected
    try:
        connection = await nats.connect(NATS_URL, connect_timeout=2)
        is_connected = True
        print("NATS подключен")

        async def handler(msg):
            raw = msg.data.decode(errors="ignore")
            try:
                data = json.loads(raw)
            except Exception:
                data = {"type": "unknown", "raw": raw}

            print("NATS сообщение получено")

            try:
                await manager.broadcast({
                    "type": "nats",
                    "payload": data
                })
            except Exception as e:
                print("NATS error:", repr(e))

        await connection.subscribe(NATS_SUBJECT, cb=handler)
        return True

    except Exception as e:
        print(f"NATS connect error: {e}. Continue without NATS.")
        is_connected = False
        connection = None
        return False


async def publish(payload: dict) -> None:
    if not is_connected or connection is None:
        return

    safe = jsonable_encoder(payload)
    await connection.publish(
        NATS_SUBJECT,
        json.dumps(safe, ensure_ascii=False).encode("utf-8"),
    )


async def disconnect_nats() -> None:
    global connection, is_connected
    try:
        if connection is not None:
            await connection.drain()
    except Exception:
        pass
    connection = None
    is_connected = False
