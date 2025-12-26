from __future__ import annotations
from datetime import datetime
import httpx
from app.config import OPEN_METEO_URL


async def fetch_weather(lat: float, lon: float) -> dict:
    params = {
        "latitude": lat,
        "longitude": lon,
        "current_weather": "true",
        "timezone": "UTC",
    }
    async with httpx.AsyncClient(timeout=20) as client:
        r = await client.get(OPEN_METEO_URL, params=params)
        r.raise_for_status()
        data = r.json()

    cw = data.get("current_weather") or {}
    time_str = cw.get("time")
    observed_at = None
    if isinstance(time_str, str):
        try:
            observed_at = datetime.fromisoformat(time_str)
        except Exception:
            observed_at = None

    return {
        "temperature": cw.get("temperature"),
        "windspeed": cw.get("windspeed"),
        "winddirection": cw.get("winddirection"),
        "weathercode": cw.get("weathercode"),
        "observed_at": observed_at,
    }
