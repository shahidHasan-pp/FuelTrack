from datetime import timedelta

from fastapi import APIRouter, Depends, Query
from sqlalchemy import desc, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models import Pump, Report
from app.security import verify_hmac_signature
from app.schemas import PumpSearchRequest
from app.services.maps_service import text_search_places

router = APIRouter()
CACHE: dict[str, tuple[float, list[dict]]] = {}


@router.get("/nearby")
async def nearby_pumps(
    lat: float,
    lng: float,
    radius_km: float = Query(default=5.0, ge=0.1, le=50.0),
    db: AsyncSession = Depends(get_db),
):
    cache_key = f"{round(lat, 3)}:{round(lng, 3)}:{round(radius_km, 2)}"
    now = __import__("time").time()
    cached = CACHE.get(cache_key)
    if cached and now - cached[0] <= 60:
        return {"success": True, "data": cached[1], "message": "Nearby pumps (cache)"}

    distance_km = 6371 * func.acos(
        func.cos(func.radians(lat))
        * func.cos(func.radians(Pump.lat))
        * func.cos(func.radians(Pump.lng) - func.radians(lng))
        + func.sin(func.radians(lat)) * func.sin(func.radians(Pump.lat))
    )

    stmt = (
        select(Pump, distance_km.label("distance_km"))
        .where(distance_km <= radius_km)
        .order_by(distance_km)
        .limit(100)
    )
    rows = (await db.execute(stmt)).all()

    payload = [
        {
            "place_id": pump.place_id,
            "name": pump.name,
            "lat": pump.lat,
            "lng": pump.lng,
            "address": pump.address,
            "current_status": pump.current_status,
            "queue_level": pump.queue_level,
            "last_verified_at": pump.last_verified_at,
            "distance_km": round(dist, 2),
        }
        for pump, dist in rows
    ]
    CACHE[cache_key] = (now, payload)
    return {"success": True, "data": payload, "message": "Nearby pumps"}


@router.get("/{place_id}")
async def pump_detail(place_id: str, db: AsyncSession = Depends(get_db)):
    pump = await db.get(Pump, place_id)
    if not pump:
        return {"success": False, "data": None, "message": "Pump not found"}

    reports = (
        await db.scalars(
            select(Report)
            .where(Report.place_id == place_id, Report.is_verified.is_(True))
            .order_by(desc(Report.created_at))
            .limit(5)
        )
    ).all()

    return {
        "success": True,
        "data": {
            "pump": {
                "place_id": pump.place_id,
                "name": pump.name,
                "lat": pump.lat,
                "lng": pump.lng,
                "address": pump.address,
                "fuel_types": pump.fuel_types,
                "current_status": pump.current_status,
                "queue_level": pump.queue_level,
                "last_verified_at": pump.last_verified_at,
            },
            "latest_reports": [
                {
                    "report_id": str(r.report_id),
                    "status": r.status,
                    "fuel_type": r.fuel_type,
                    "wait_time_min": r.wait_time_min,
                    "trust_score": r.trust_score,
                    "created_at": r.created_at,
                }
                for r in reports
            ],
        },
        "message": "Pump detail",
    }


@router.post("/search", dependencies=[Depends(verify_hmac_signature)])
async def search_pumps(payload: PumpSearchRequest, db: AsyncSession = Depends(get_db)):
    places = await text_search_places(payload.query)
    saved: list[dict] = []

    for p in places:
        place_id = p.get("place_id")
        if not place_id:
            continue
        loc = p.get("geometry", {}).get("location", {})
        pump = await db.get(Pump, place_id)
        if not pump:
            pump = Pump(
                place_id=place_id,
                name=p.get("name", "Unnamed Pump"),
                address=p.get("formatted_address"),
                lat=float(loc.get("lat", 0.0)),
                lng=float(loc.get("lng", 0.0)),
                fuel_types={"octane": True, "diesel": True, "cng": True},
            )
            db.add(pump)
        saved.append(
            {
                "place_id": place_id,
                "name": p.get("name"),
                "address": p.get("formatted_address"),
                "lat": loc.get("lat"),
                "lng": loc.get("lng"),
            }
        )

    await db.commit()
    return {"success": True, "data": saved, "message": "Search completed"}
