from datetime import UTC, datetime

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import RewardsLog, User

ACTION_POINTS = {
    "verified_report": 10,
    "daily_first_report": 5,
    "receipt_upload": 3,
    "referred_user_joined": 20,
    "ad_interstitial_view": 0,
}


async def award_coins(db: AsyncSession, user_id, action: str, note: str | None = None) -> int:
    points = ACTION_POINTS.get(action, 0)
    if action == "daily_first_report":
        already = await db.scalar(
            select(func.count(RewardsLog.reward_id)).where(
                RewardsLog.user_id == user_id,
                RewardsLog.action == "daily_first_report",
                RewardsLog.award_date == datetime.now(UTC).date(),
            )
        )
        if already:
            return 0

    user = await db.get(User, user_id)
    if not user:
        return 0

    user.fuel_coins += points
    log = RewardsLog(user_id=user_id, action=action, points=points, note=note)
    db.add(log)
    await db.flush()
    return points
