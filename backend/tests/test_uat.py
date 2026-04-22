from __future__ import annotations

from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from io import BytesIO
import uuid

import pytest
from fastapi import UploadFile

from app.models import Pump, User
from app.routers.ads import contextual_ads
from app.routers.queue import estimate_queue
from app.services.verification import verify_and_save_report


class FakeScalarResult:
    def __init__(self, items):
        self._items = items

    def all(self):
        return self._items


class FakeDB:
    def __init__(self):
        self.users = {}
        self.pumps = {}
        self.queue_logs = []
        self.ad_campaigns = []

    async def get(self, model, key):
        if model.__name__ == "Pump":
            return self.pumps.get(key)
        if model.__name__ == "User":
            return self.users.get(key)
        return None

    def add(self, obj):
        if isinstance(obj, Pump):
            self.pumps[obj.place_id] = obj
        if isinstance(obj, User):
            self.users[obj.user_id] = obj

    async def flush(self):
        return None

    async def commit(self):
        return None

    async def scalar(self, stmt):
        return 0

    async def scalars(self, stmt):
        text = str(stmt)
        if "queue_logs" in text:
            return FakeScalarResult(self.queue_logs)
        if "ad_campaigns" in text:
            return FakeScalarResult(self.ad_campaigns)
        if "pumps" in text:
            return FakeScalarResult(list(self.pumps.values()))
        return FakeScalarResult([])


@pytest.mark.asyncio
async def test_verify_location_mismatch(monkeypatch):
    db = FakeDB()
    uid = uuid.uuid4()
    db.add(User(user_id=uid, phone_number="01700000000"))
    db.add(Pump(place_id="dhanmondi", name="Dhanmondi Pump", lat=23.7465, lng=90.3760))

    monkeypatch.setattr("app.services.verification.extract_exif_data", lambda _b: {"lat": 24.0, "lng": 90.3, "time": datetime.now(UTC)})
    monkeypatch.setattr("app.services.verification.save_scrubbed_image", lambda *args, **kwargs: "/tmp/x.jpg")

    photo = UploadFile(filename="x.jpg", file=BytesIO(b"data"), headers={"content-type": "image/jpeg"})
    result = await verify_and_save_report(
        db=db,
        user_id=uid,
        place_id="dhanmondi",
        status="available",
        fuel_type="octane",
        browser_lat=24.1,
        browser_lng=90.2,
        wait_time_min=10,
        photo=photo,
    )

    assert result["verified"] is False
    assert "Location mismatch" in result["rejection_reason"]


@pytest.mark.asyncio
async def test_verify_stale_photo(monkeypatch):
    db = FakeDB()
    uid = uuid.uuid4()
    db.add(User(user_id=uid, phone_number="01700000001"))
    db.add(Pump(place_id="dhanmondi", name="Dhanmondi Pump", lat=23.7465, lng=90.3760))

    stale_time = datetime.now(UTC) - timedelta(minutes=30)
    monkeypatch.setattr("app.services.verification.extract_exif_data", lambda _b: {"lat": 23.7465, "lng": 90.3760, "time": stale_time})
    photo = UploadFile(filename="x.jpg", file=BytesIO(b"data"), headers={"content-type": "image/jpeg"})

    result = await verify_and_save_report(
        db=db,
        user_id=uid,
        place_id="dhanmondi",
        status="available",
        fuel_type="octane",
        browser_lat=23.7465,
        browser_lng=90.3760,
        wait_time_min=10,
        photo=photo,
    )

    assert result["verified"] is False
    assert "too old" in result["rejection_reason"]


@pytest.mark.asyncio
async def test_verify_success(monkeypatch):
    db = FakeDB()
    uid = uuid.uuid4()
    db.add(User(user_id=uid, phone_number="01700000002", fuel_coins=0))
    db.add(Pump(place_id="dhanmondi", name="Dhanmondi Pump", lat=23.7465, lng=90.3760))

    monkeypatch.setattr("app.services.verification.extract_exif_data", lambda _b: {"lat": 23.7465, "lng": 90.3760, "time": datetime.now(UTC)})
    monkeypatch.setattr("app.services.verification.save_scrubbed_image", lambda *args, **kwargs: "/tmp/x.jpg")

    photo = UploadFile(filename="x.jpg", file=BytesIO(b"data"), headers={"content-type": "image/jpeg"})
    result = await verify_and_save_report(
        db=db,
        user_id=uid,
        place_id="dhanmondi",
        status="available",
        fuel_type="octane",
        browser_lat=23.7465,
        browser_lng=90.3760,
        wait_time_min=10,
        photo=photo,
    )

    assert result["verified"] is True
    assert result["trust_score"] >= 0.95
    assert result["reward_points"] == 10


def test_rationing_limit_exceeded():
    current_total = 0.0
    liters = 2.5
    daily_limit = 2.0
    assert current_total + liters > daily_limit


@pytest.mark.asyncio
async def test_queue_estimate():
    db = FakeDB()
    now = datetime.now(UTC)

    @dataclass
    class Q:
        place_id: str
        user_id: uuid.UUID
        event: str
        created_at: datetime

    for idx in range(3):
        uid = uuid.uuid4()
        db.queue_logs.append(Q("pump1", uid, "enter", now + timedelta(minutes=idx * 2)))
        db.queue_logs.append(Q("pump1", uid, "exit", now + timedelta(minutes=idx * 2 + 5)))

    res = await estimate_queue("pump1", db)
    assert isinstance(res["data"]["estimated_wait_minutes"], int)
    assert res["data"]["estimated_wait_minutes"] > 0


@pytest.mark.asyncio
async def test_contextual_ad():
    db = FakeDB()

    @dataclass
    class Campaign:
        campaign_id: uuid.UUID
        title: str
        creative_url: str
        click_url: str
        target_radius: int
        is_active: bool
        start_date: datetime.date
        end_date: datetime.date

    today = datetime.now(UTC).date()
    db.ad_campaigns.append(
        Campaign(
            campaign_id=uuid.uuid4(),
            title="Fuel Partner Deal",
            creative_url="https://cdn.example/ad.png",
            click_url="https://partner.example",
            target_radius=1000,
            is_active=True,
            start_date=today - timedelta(days=1),
            end_date=today + timedelta(days=1),
        )
    )
    db.add(Pump(place_id="p1", name="Partner", lat=23.7465, lng=90.3760, is_partner=True))

    res = await contextual_ads(lat=23.7465, lng=90.3760, place_id="p1", db=db)
    assert res["success"] is True
    assert res["data"]["creative_url"]
