import uuid
from datetime import date, datetime

from sqlalchemy import Boolean, Date, DateTime, Float, ForeignKey, Integer, String, Text, UniqueConstraint, text
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class User(Base):
    __tablename__ = "users"

    user_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, server_default=text("gen_random_uuid()"))
    phone_number: Mapped[str | None] = mapped_column(String(15), unique=True, nullable=True, index=True)
    display_name: Mapped[str | None] = mapped_column(String(80))
    car_type: Mapped[str | None] = mapped_column(String(80))
    rep_score: Mapped[float] = mapped_column(Float, default=100.0, server_default=text("100.0"))
    fuel_coins: Mapped[int] = mapped_column(Integer, default=0, server_default=text("0"))
    is_verified: Mapped[bool] = mapped_column(Boolean, default=False, server_default=text("false"))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=text("now()"))

    reports: Mapped[list["Report"]] = relationship(back_populates="user")
    rationing_logs: Mapped[list["RationingLog"]] = relationship(back_populates="user")
    queue_logs: Mapped[list["QueueLog"]] = relationship(back_populates="user")
    rewards: Mapped[list["RewardsLog"]] = relationship(back_populates="user")


class Pump(Base):
    __tablename__ = "pumps"

    place_id: Mapped[str] = mapped_column(String(255), primary_key=True)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    lat: Mapped[float] = mapped_column(Float, nullable=False)
    lng: Mapped[float] = mapped_column(Float, nullable=False)
    address: Mapped[str | None] = mapped_column(Text)
    fuel_types: Mapped[dict | None] = mapped_column(JSONB)
    current_status: Mapped[str] = mapped_column(String(20), default="unknown", server_default=text("'unknown'"))
    queue_level: Mapped[int] = mapped_column(Integer, default=0, server_default=text("0"))
    last_verified_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    bgb_deployed: Mapped[bool] = mapped_column(Boolean, default=False, server_default=text("false"))
    is_partner: Mapped[bool] = mapped_column(Boolean, default=False, server_default=text("false"))

    reports: Mapped[list["Report"]] = relationship(back_populates="pump")
    rationing_logs: Mapped[list["RationingLog"]] = relationship(back_populates="pump")
    queue_logs: Mapped[list["QueueLog"]] = relationship(back_populates="pump")


class Report(Base):
    __tablename__ = "reports"

    report_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, server_default=text("gen_random_uuid()"))
    user_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.user_id"), nullable=False)
    place_id: Mapped[str] = mapped_column(ForeignKey("pumps.place_id"), nullable=False)
    status: Mapped[str] = mapped_column(String(20), nullable=False)
    fuel_type: Mapped[str | None] = mapped_column(String(20))
    photo_url: Mapped[str | None] = mapped_column(Text)
    is_verified: Mapped[bool] = mapped_column(Boolean, default=False, server_default=text("false"))
    trust_score: Mapped[float | None] = mapped_column(Float)
    wait_time_min: Mapped[int | None] = mapped_column(Integer)
    exif_lat: Mapped[float | None] = mapped_column(Float)
    exif_lng: Mapped[float | None] = mapped_column(Float)
    exif_time: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    browser_lat: Mapped[float | None] = mapped_column(Float)
    browser_lng: Mapped[float | None] = mapped_column(Float)
    rejection_reason: Mapped[str | None] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=text("now()"))
    expires_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))

    user: Mapped["User"] = relationship(back_populates="reports")
    pump: Mapped["Pump"] = relationship(back_populates="reports")


class RationingLog(Base):
    __tablename__ = "rationing_logs"

    log_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.user_id"), nullable=False)
    place_id: Mapped[str] = mapped_column(ForeignKey("pumps.place_id"), nullable=False)
    liters_filled: Mapped[float] = mapped_column(Float, nullable=False)
    fuel_type: Mapped[str | None] = mapped_column(String(20))
    receipt_url: Mapped[str | None] = mapped_column(Text)
    ocr_raw_text: Mapped[str | None] = mapped_column(Text)
    date_logged: Mapped[date] = mapped_column(Date, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=text("now()"))

    user: Mapped["User"] = relationship(back_populates="rationing_logs")
    pump: Mapped["Pump"] = relationship(back_populates="rationing_logs")


class AdCampaign(Base):
    __tablename__ = "ad_campaigns"

    campaign_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    advertiser_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True))
    title: Mapped[str | None] = mapped_column(String(255))
    creative_url: Mapped[str | None] = mapped_column(Text)
    click_url: Mapped[str | None] = mapped_column(Text)
    target_radius: Mapped[int] = mapped_column(Integer, default=500, server_default=text("500"))
    cpm_rate: Mapped[float | None] = mapped_column(Float)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, server_default=text("true"))
    start_date: Mapped[date | None] = mapped_column(Date)
    end_date: Mapped[date | None] = mapped_column(Date)


class QueueLog(Base):
    __tablename__ = "queue_logs"

    log_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    place_id: Mapped[str] = mapped_column(ForeignKey("pumps.place_id"), nullable=False)
    user_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.user_id"), nullable=False)
    event: Mapped[str] = mapped_column(String(10), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=text("now()"))

    pump: Mapped["Pump"] = relationship(back_populates="queue_logs")
    user: Mapped["User"] = relationship(back_populates="queue_logs")


class RewardsLog(Base):
    __tablename__ = "rewards_log"
    __table_args__ = (UniqueConstraint("user_id", "action", "award_date", name="uq_user_action_award_date"),)

    reward_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.user_id"), nullable=False)
    action: Mapped[str] = mapped_column(String(50), nullable=False)
    points: Mapped[int] = mapped_column(Integer, nullable=False)
    note: Mapped[str | None] = mapped_column(Text)
    award_date: Mapped[date] = mapped_column(Date, server_default=text("CURRENT_DATE"))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=text("now()"))

    user: Mapped["User"] = relationship(back_populates="rewards")


class RefreshToken(Base):
    __tablename__ = "refresh_tokens"

    token_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.user_id"), nullable=False, index=True)
    token_hash: Mapped[str] = mapped_column(String(255), nullable=False, unique=True)
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=text("now()"))
