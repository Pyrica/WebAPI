from __future__ import annotations
import asyncio
from fastapi import FastAPI
from app.tasks.background_task import run_once


def register_tasks(app: FastAPI) -> None:
    @app.post("/tasks/run")
    async def tasks_run():
        asyncio.create_task(run_once(origin="manual_run"))
        return {"status": "queued"}
