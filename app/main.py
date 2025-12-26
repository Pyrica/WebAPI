from __future__ import annotations
import time
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from sqlmodel import SQLModel
from app.ws.routes import register_ws
from app.db.session import engine
from app.api.items import register_items
from app.api.tasks import register_tasks
from app.tasks.background_task import start_background_task, stop_background_task
from app.nats.client import connect_nats, disconnect_nats


app = FastAPI(title="Weather Async Backend", version="1.0")


app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.middleware("http")
async def log_requests(request: Request, call_next):
    start_time = time.time()
    response = await call_next(request)
    process_time = time.time() - start_time
    response.headers["X-Process-Time"] = str(process_time)
    print(f"Request to {request.url.path} processed in {process_time:.4f} seconds")
    return response


register_items(app)
register_tasks(app)
register_ws(app)


@app.on_event("startup")
async def on_startup():
    async with engine.begin() as conn:
        await conn.run_sync(SQLModel.metadata.create_all)

    await connect_nats()
    start_background_task()


@app.on_event("shutdown")
async def on_shutdown():
    await stop_background_task()
    await disconnect_nats()
