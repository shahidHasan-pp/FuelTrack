import uuid

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models import RefreshToken, User
from app.schemas import LoginRequest, RefreshTokenRequest
from app.security import create_access_token, create_refresh_token, decode_token, hash_token

router = APIRouter()


@router.post("/login")
@router.post("/enter")
async def login(payload: LoginRequest, db: AsyncSession = Depends(get_db)):
    normalized_name = payload.display_name.strip()
    user = await db.scalar(select(User).where(User.display_name == normalized_name))
    if not user:
        seed = uuid.uuid4().hex
        # Keep compatibility with older DB schemas that may still require
        # non-null/unique phone_number.
        guest_phone = str(int(seed[:11], 16) % 10**11).zfill(11)
        user = User(
            display_name=normalized_name,
            phone_number=guest_phone,
        )
        db.add(user)
        await db.flush()

    access_token = create_access_token(str(user.user_id))
    refresh_token, refresh_expire = create_refresh_token(str(user.user_id))
    db.add(RefreshToken(user_id=user.user_id, token_hash=hash_token(refresh_token), expires_at=refresh_expire))
    await db.commit()

    return {
        "success": True,
        "data": {
            "access_token": access_token,
            "refresh_token": refresh_token,
            "token_type": "bearer",
            "user": {
                "user_id": str(user.user_id),
                "display_name": user.display_name,
                "phone_number": user.phone_number,
            },
        },
        "message": "Entered",
    }


@router.post("/refresh")
async def refresh_token(payload: RefreshTokenRequest, db: AsyncSession = Depends(get_db)):
    decoded = decode_token(payload.refresh_token)
    if decoded.get("type") != "refresh":
        raise HTTPException(status_code=401, detail="Invalid refresh token")

    token_hash = hash_token(payload.refresh_token)
    token_row = await db.scalar(select(RefreshToken).where(RefreshToken.token_hash == token_hash))
    if not token_row:
        raise HTTPException(status_code=401, detail="Refresh token not recognized")

    access_token = create_access_token(decoded["sub"])
    return {"success": True, "data": {"access_token": access_token}, "message": "Token refreshed"}
