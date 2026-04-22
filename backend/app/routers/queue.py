from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import desc, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models import QueueLog
from app.schemas import QueueLogRequest
from app.security import get_current_user, verify_hmac_signature

router = APIRouter()


@router.post("/log", dependencies=[Depends(verify_hmac_signature)])
async def log_queue(payload: QueueLogRequest, user=Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    if payload.event not in {"enter", "exit"}:
        raise HTTPException(status_code=400, detail="event must be enter or exit")
    db.add(QueueLog(place_id=payload.place_id, user_id=user.user_id, event=payload.event))
    await db.commit()
    return {"success": True, "data": {"logged": True}, "message": "Queue event logged"}


@router.get("/{place_id}/estimate")
async def estimate_queue(place_id: str, db: AsyncSession = Depends(get_db)):
    rows = (
        await db.scalars(
            select(QueueLog)
            .where(QueueLog.place_id == place_id)
            .order_by(desc(QueueLog.created_at))
            .limit(200)
        )
    ).all()
    rows = list(reversed(rows))

    enter_by_user = {}
    durations = []

    for log in rows:
        if log.event == "enter":
            enter_by_user[log.user_id] = log.created_at
        elif log.event == "exit" and log.user_id in enter_by_user:
            start = enter_by_user.pop(log.user_id)
            durations.append((log.created_at - start).total_seconds() / 60)

    active_users = len(enter_by_user)
    if durations:
        sample = durations[-30:]
        estimate = max(1, int(sum(sample) / len(sample)))
    else:
        estimate = 0

    return {
        "success": True,
        "data": {"estimated_wait_minutes": estimate, "active_users": active_users},
        "message": "Queue estimate",
    }
