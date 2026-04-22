from datetime import datetime
from typing import Any

from pydantic import BaseModel, Field


class APIResponse(BaseModel):
    success: bool = True
    data: Any = None
    message: str = "ok"


class LoginRequest(BaseModel):
    display_name: str = Field(min_length=2, max_length=80)


class RefreshTokenRequest(BaseModel):
    refresh_token: str


class QueueLogRequest(BaseModel):
    place_id: str
    event: str


class PumpSearchRequest(BaseModel):
    query: str


class PublicUser(BaseModel):
    user_id: str
    display_name: str | None = None
    masked_phone: str


class QueueEstimate(BaseModel):
    estimated_wait_minutes: int
    active_users: int


class ContextAd(BaseModel):
    campaign_id: str
    title: str
    creative_url: str
    click_url: str
    type: str


class ReportVerifyResult(BaseModel):
    verified: bool
    trust_score: float | None = None
    reward_points: int | None = None
    rejection_reason: str | None = None
    message: str


class RationingResult(BaseModel):
    liters_filled: float
    daily_limit: float
    remaining_balance: float
    date_logged: datetime
