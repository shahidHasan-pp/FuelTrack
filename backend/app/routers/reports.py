from datetime import UTC, datetime, timedelta

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from sqlalchemy import desc, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models import Report
from app.security import get_current_user, verify_hmac_signature
from app.services.verification import verify_and_save_report

router = APIRouter()


@router.post("/verify", dependencies=[Depends(verify_hmac_signature)])
async def verify_report(
    place_id: str = Form(...),
    fuel_type: str = Form(...),
    status: str = Form(...),
    browser_lat: float = Form(...),
    browser_lng: float = Form(...),
    wait_time_min: int = Form(default=0),
    photo: UploadFile = File(...),
    user=Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    one_hour_ago = datetime.now(UTC) - timedelta(hours=1)
    recent_count = await db.scalar(
        select(func.count(Report.report_id)).where(Report.user_id == user.user_id, Report.created_at >= one_hour_ago)
    )
    if recent_count and recent_count >= 10:
        raise HTTPException(status_code=429, detail="Rate limit exceeded: max 10 reports/hour")

    result = await verify_and_save_report(
        db=db,
        user_id=user.user_id,
        place_id=place_id,
        status=status,
        fuel_type=fuel_type,
        browser_lat=browser_lat,
        browser_lng=browser_lng,
        wait_time_min=wait_time_min,
        photo=photo,
    )

    return {"success": result.get("verified", False), "data": result, "message": result.get("message", "Report processed")}


@router.get("/{place_id}")
async def get_reports(place_id: str, db: AsyncSession = Depends(get_db)):
    rows = (
        await db.scalars(
            select(Report)
            .where(Report.place_id == place_id, Report.is_verified.is_(True))
            .order_by(desc(Report.created_at))
            .limit(10)
        )
    ).all()

    data = [
        {
            "report_id": str(r.report_id),
            "status": r.status,
            "fuel_type": r.fuel_type,
            "wait_time_min": r.wait_time_min,
            "trust_score": r.trust_score,
            "created_at": r.created_at,
            "photo_url": r.photo_url,
        }
        for r in rows
    ]
    return {"success": True, "data": data, "message": "Latest reports"}
