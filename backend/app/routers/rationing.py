from datetime import UTC, datetime
from pathlib import Path

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import get_settings
from app.database import get_db
from app.models import RationingLog
from app.security import get_current_user, verify_hmac_signature
from app.services.ocr_service import read_receipt_ocr
from app.services.reward_service import award_coins

router = APIRouter()
settings = get_settings()


def daily_limit_from_car_type(car_type: str | None) -> float:
    if car_type and "bike" in car_type.lower():
        return 2.0
    return 10.0


@router.post("/upload-receipt", dependencies=[Depends(verify_hmac_signature)])
async def upload_receipt(
    place_id: str = Form(...),
    fuel_type: str = Form(...),
    receipt_photo: UploadFile = File(...),
    user=Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    upload_dir = Path(settings.upload_dir)
    upload_dir.mkdir(parents=True, exist_ok=True)
    file_path = upload_dir / f"receipt_{user.user_id}_{int(datetime.now(UTC).timestamp())}.jpg"
    file_path.write_bytes(await receipt_photo.read())

    ocr_text, liters = read_receipt_ocr(file_path)
    if liters is None:
        raise HTTPException(status_code=400, detail="Could not detect liters from receipt")

    today = datetime.now(UTC).date()
    current_total = await db.scalar(
        select(func.coalesce(func.sum(RationingLog.liters_filled), 0.0)).where(
            RationingLog.user_id == user.user_id,
            RationingLog.date_logged == today,
        )
    )

    daily_limit = daily_limit_from_car_type(user.car_type)
    if float(current_total) + liters > daily_limit:
        raise HTTPException(status_code=400, detail="Daily ration limit exceeded")

    log = RationingLog(
        user_id=user.user_id,
        place_id=place_id,
        liters_filled=liters,
        fuel_type=fuel_type,
        receipt_url=str(file_path),
        ocr_raw_text=ocr_text,
        date_logged=today,
    )
    db.add(log)
    await award_coins(db, user.user_id, "receipt_upload")
    await db.commit()

    remaining = daily_limit - (float(current_total) + liters)
    return {
        "success": True,
        "data": {
            "liters_filled": liters,
            "daily_limit": daily_limit,
            "remaining_balance": max(0.0, round(remaining, 2)),
            "ocr_raw_text": ocr_text,
        },
        "message": "Receipt processed",
    }


@router.get("/my-log")
async def my_log(user=Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    today = datetime.now(UTC).date()
    rows = (
        await db.scalars(
            select(RationingLog)
            .where(RationingLog.user_id == user.user_id, RationingLog.date_logged == today)
            .order_by(RationingLog.created_at.desc())
        )
    ).all()
    data = [
        {
            "log_id": str(r.log_id),
            "liters_filled": r.liters_filled,
            "fuel_type": r.fuel_type,
            "created_at": r.created_at,
            "place_id": r.place_id,
        }
        for r in rows
    ]
    return {"success": True, "data": data, "message": "Today logs"}
