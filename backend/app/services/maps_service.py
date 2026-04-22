import math
from datetime import UTC, datetime

import httpx

from app.config import get_settings

settings = get_settings()


def haversine_meters(lat1: float, lng1: float, lat2: float, lng2: float) -> float:
    r = 6371000
    phi1 = math.radians(lat1)
    phi2 = math.radians(lat2)
    d_phi = math.radians(lat2 - lat1)
    d_lambda = math.radians(lng2 - lng1)

    a = math.sin(d_phi / 2) ** 2 + math.cos(phi1) * math.cos(phi2) * math.sin(d_lambda / 2) ** 2
    return 2 * r * math.atan2(math.sqrt(a), math.sqrt(1 - a))


async def fetch_place_geometry(place_id: str) -> tuple[float, float] | None:
    if not settings.google_maps_api_key:
        return None
    url = "https://maps.googleapis.com/maps/api/place/details/json"
    params = {
        "place_id": place_id,
        "fields": "geometry/location",
        "key": settings.google_maps_api_key,
    }
    async with httpx.AsyncClient(timeout=10) as client:
        resp = await client.get(url, params=params)
        resp.raise_for_status()
        payload = resp.json()

    result = payload.get("result", {})
    loc = result.get("geometry", {}).get("location")
    if not loc:
        return None
    return float(loc["lat"]), float(loc["lng"])


async def text_search_places(query: str) -> list[dict]:
    if not settings.google_maps_api_key:
        return []
    url = "https://maps.googleapis.com/maps/api/place/textsearch/json"
    params = {"query": query, "key": settings.google_maps_api_key}
    async with httpx.AsyncClient(timeout=10) as client:
        resp = await client.get(url, params=params)
        resp.raise_for_status()
        payload = resp.json()
    return payload.get("results", [])


def utcnow() -> datetime:
    return datetime.now(UTC)
