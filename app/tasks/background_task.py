from __future__ import annotations
import asyncio
from datetime import datetime
from app.config import DEFAULT_CITIES, INTERVAL_SECONDS
from app.db.session import DBSession
from app.models.models import ItemModel
from app.services.parser import fetch_weather
from app.ws.manager import manager
from app.nats.client import publish


def log_bg(text: str) -> None:
    print(f"ФОН: {text}")


_task = None


async def run_once(origin: str = "auto") -> dict:
    log_bg(f"запуск ({origin})")
    created_ids: list[int] = []
    async with DBSession() as db:
        for c in DEFAULT_CITIES:
            w = await fetch_weather(c["lat"], c["lon"])
            obj = ItemModel(
                city=c["city"],
                latitude=c["lat"],
                longitude=c["lon"],
                temperature=w["temperature"],
                windspeed=w["windspeed"],
                winddirection=w["winddirection"],
                weathercode=w["weathercode"],
                observed_at=w["observed_at"],
                origin=origin,
            )
            db.add(obj)
            await db.commit()
            await db.refresh(obj)
            created_ids.append(obj.id)

            event = {
                "event": "item_created",
                "source": origin,
                "ts": datetime.utcnow().isoformat() + "Z",
                "item": obj.model_dump(),
            }
            await manager.broadcast(event)
            await publish(event)

    log_bg(f"готово ({origin})")

    finished = {
        "event": "parser_finished",
        "source": origin,
        "ts": datetime.utcnow().isoformat() + "Z",
        "created_ids": created_ids,
    }
    await manager.broadcast(finished)
    await publish(finished)
    return finished


async def auto_loop():
    try:
        log_bg("автозапуск: первый запуск")
        await run_once(origin="auto")
        while True:
            log_bg(f"ожидание {INTERVAL_SECONDS} сек")
            await asyncio.sleep(INTERVAL_SECONDS)
            await run_once(origin="auto")
    except asyncio.CancelledError:
        log_bg("остановлено")
        return
    except Exception as e:
        print("ошбка:", repr(e))


def start_background_task():
    global _task
    if _task is None or _task.done():
        _task = asyncio.create_task(auto_loop())


async def stop_background_task():
    global _task
    if _task and not _task.done():
        _task.cancel()
        try:
            await asyncio.wait_for(_task, timeout=5)
        except Exception:
            pass
