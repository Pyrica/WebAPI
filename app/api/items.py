from __future__ import annotations
from datetime import datetime
from fastapi import FastAPI, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.session import get_db
from app.models.models import ItemModel
from app.ws.manager import manager
from app.nats.client import publish
from app.services.parser import fetch_weather


class ItemCreate(BaseModel):
    city: str
    latitude: float
    longitude: float


class ItemUpdate(BaseModel):
    city: str | None = None
    latitude: float | None = None
    longitude: float | None = None


def register_items(app: FastAPI) -> None:
    @app.get("/items", response_model=list[ItemModel])
    async def get_items(db: AsyncSession = Depends(get_db)):
        stmt = select(ItemModel).order_by(ItemModel.id.asc())
        res = await db.execute(stmt)
        return res.scalars().all()

    @app.get("/items/{item_id}", response_model=ItemModel)
    async def get_item(item_id: int, db: AsyncSession = Depends(get_db)):
        obj = await db.get(ItemModel, item_id)
        if not obj:
            raise HTTPException(status_code=404, detail="Item not found")
        return obj

    @app.post("/items", response_model=ItemModel, status_code=201)
    async def create_item(payload: ItemCreate, db: AsyncSession = Depends(get_db)):
        w = await fetch_weather(payload.latitude, payload.longitude)

        obj = ItemModel(
            city=payload.city,
            latitude=payload.latitude,
            longitude=payload.longitude,
            temperature=w["temperature"],
            windspeed=w["windspeed"],
            winddirection=w["winddirection"],
            weathercode=w["weathercode"],
            observed_at=w["observed_at"],
            origin="manual",
        )
        db.add(obj)
        await db.commit()
        await db.refresh(obj)

        event = {
            "event": "item_created",
            "source": "manual",
            "ts": datetime.utcnow().isoformat() + "Z",
            "item": obj.model_dump(),
        }
        await manager.broadcast(event)
        await publish(event)
        return obj

    @app.patch("/items/{item_id}", response_model=ItemModel)
    async def patch_item(item_id: int, upd: ItemUpdate, db: AsyncSession = Depends(get_db)):
        obj = await db.get(ItemModel, item_id)
        if not obj:
            raise HTTPException(status_code=404, detail="Item not found")

        if upd.city is not None:
            obj.city = upd.city
        if upd.latitude is not None:
            obj.latitude = upd.latitude
        if upd.longitude is not None:
            obj.longitude = upd.longitude

        await db.commit()
        await db.refresh(obj)

        event = {
            "event": "item_updated",
            "source": "manual",
            "ts": datetime.utcnow().isoformat() + "Z",
            "item": obj.model_dump(),
        }
        await manager.broadcast(event)
        await publish(event)
        return obj

    @app.delete("/items/{item_id}", status_code=204)
    async def delete_item(item_id: int, db: AsyncSession = Depends(get_db)):
        obj = await db.get(ItemModel, item_id)
        if not obj:
            raise HTTPException(status_code=404, detail="Item not found")

        await db.delete(obj)
        await db.commit()

        event = {
            "event": "item_deleted",
            "source": "manual",
            "ts": datetime.utcnow().isoformat() + "Z",
            "id": item_id,
        }
        await manager.broadcast(event)
        await publish(event)
        return None
