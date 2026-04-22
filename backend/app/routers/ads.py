from datetime import UTC, datetime

from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models import AdCampaign, Pump
from app.services.maps_service import haversine_meters

router = APIRouter()


@router.get("/contextual")
async def contextual_ads(lat: float, lng: float, place_id: str | None = None, db: AsyncSession = Depends(get_db)):
    today = datetime.now(UTC).date()
    campaigns = (
        await db.scalars(
            select(AdCampaign).where(
                AdCampaign.is_active.is_(True),
                AdCampaign.start_date <= today,
                AdCampaign.end_date >= today,
            )
        )
    ).all()

    pump_stmt = select(Pump).where(Pump.is_partner.is_(True))
    if place_id:
        pump_stmt = pump_stmt.where(Pump.place_id == place_id)
    partner_pumps = (await db.scalars(pump_stmt)).all()

    for campaign in campaigns:
        for pump in partner_pumps:
            if haversine_meters(lat, lng, pump.lat, pump.lng) <= campaign.target_radius:
                ad_type = "proximity_banner" if place_id else "interstitial"
                return {
                    "success": True,
                    "data": {
                        "campaign_id": str(campaign.campaign_id),
                        "title": campaign.title,
                        "creative_url": campaign.creative_url,
                        "click_url": campaign.click_url,
                        "type": ad_type,
                    },
                    "message": "Contextual ad",
                }

    return {"success": True, "data": None, "message": "No active campaign in range"}
