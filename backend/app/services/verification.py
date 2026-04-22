from __future__ import annotations

from datetime import timedelta
from pathlib import Path

import cv2
import numpy as np
from fastapi import UploadFile
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import get_settings
from app.models import Pump, Report
from app.services.exif_service import EXIFExtractionError, extract_exif_data
from app.services.maps_service import fetch_place_geometry, haversine_meters, utcnow
from app.services.reward_service import award_coins

settings = get_settings()


def _blur_regions(image: np.ndarray) -> np.ndarray:
    # Lightweight privacy scrub: blur detected face regions.
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")
    faces = face_cascade.detectMultiScale(gray, scaleFactor=1.1, minNeighbors=5, minSize=(24, 24))

    for (x, y, w, h) in faces:
        roi = image[y : y + h, x : x + w]
        image[y : y + h, x : x + w] = cv2.GaussianBlur(roi, (31, 31), 0)

    return image


async def save_scrubbed_image(place_id: str, report_id: str, photo_bytes: bytes) -> str:
    upload_dir = Path(settings.upload_dir)
    upload_dir.mkdir(parents=True, exist_ok=True)

    np_arr = np.frombuffer(photo_bytes, np.uint8)
    image = cv2.imdecode(np_arr, cv2.IMREAD_COLOR)
    if image is None:
        out_path = upload_dir / f"{place_id}_{report_id}.jpg"
        out_path.write_bytes(photo_bytes)
        return str(out_path)

    scrubbed = _blur_regions(image)
    out_path = upload_dir / f"{place_id}_{report_id}.jpg"
    cv2.imwrite(str(out_path), scrubbed)
    return str(out_path)


async def verify_and_save_report(
    *,
    db: AsyncSession,
    user_id,
    place_id: str,
    status: str,
    fuel_type: str,
    browser_lat: float,
    browser_lng: float,
    wait_time_min: int,
    photo: UploadFile,
) -> dict:
    photo_bytes = await photo.read()
    max_bytes = settings.max_photo_size_mb * 1024 * 1024
    if len(photo_bytes) > max_bytes:
        return {"verified": False, "message": "Photo exceeds max size", "rejection_reason": "Max file size exceeded."}

    if photo.content_type not in {"image/jpeg", "image/png"}:
        return {"verified": False, "message": "Unsupported file type", "rejection_reason": "Accepted MIME: image/jpeg, image/png only."}

    try:
        exif = extract_exif_data(photo_bytes)
    except EXIFExtractionError as exc:
        if status == "available":
            return {"verified": False, "message": "Verification failed", "rejection_reason": str(exc)}
        exif = {"lat": None, "lng": None, "time": None}

    if exif.get("time"):
        delta = abs((utcnow() - exif["time"]).total_seconds())
        if delta > 15 * 60:
            return {
                "verified": False,
                "message": "Verification failed",
                "rejection_reason": "Photo is too old or timestamp mismatch.",
            }

    pump_loc = await fetch_place_geometry(place_id)
    pump = await db.get(Pump, place_id)
    if not pump and pump_loc:
        pump = Pump(place_id=place_id, name="Unknown Pump", lat=pump_loc[0], lng=pump_loc[1], current_status="unknown")
        db.add(pump)
        await db.flush()

    if not pump:
        return {"verified": False, "message": "Verification failed", "rejection_reason": "Unknown pump/place_id."}

    place_lat, place_lng = pump.lat, pump.lng
    exif_pass = False
    browser_pass = False

    if exif.get("lat") is not None and exif.get("lng") is not None:
        exif_distance = haversine_meters(exif["lat"], exif["lng"], place_lat, place_lng)
        exif_pass = exif_distance <= 100

    browser_distance = haversine_meters(browser_lat, browser_lng, place_lat, place_lng)
    browser_pass = browser_distance <= 100

    if not exif_pass and not browser_pass:
        return {
            "verified": False,
            "message": "Verification failed",
            "rejection_reason": "Location mismatch. Photo taken too far from this pump.",
        }

    trust_score = 0.98 if exif_pass and browser_pass else 0.60
    is_verified = trust_score >= 0.95

    now = utcnow()
    report = Report(
        user_id=user_id,
        place_id=place_id,
        status=status,
        fuel_type=fuel_type,
        is_verified=is_verified,
        trust_score=trust_score,
        wait_time_min=wait_time_min,
        exif_lat=exif.get("lat"),
        exif_lng=exif.get("lng"),
        exif_time=exif.get("time"),
        browser_lat=browser_lat,
        browser_lng=browser_lng,
        expires_at=now + timedelta(hours=2),
    )
    db.add(report)
    await db.flush()

    report.photo_url = await save_scrubbed_image(place_id, str(report.report_id), photo_bytes)

    if is_verified:
        pump.current_status = status
        pump.last_verified_at = now

    points = 0
    if is_verified:
        points += await award_coins(db, user_id, "verified_report")

    await db.commit()

    return {
        "verified": is_verified,
        "trust_score": trust_score,
        "reward_points": points,
        "message": "Report live for 2 hours" if is_verified else "Queued for manual review",
    }
