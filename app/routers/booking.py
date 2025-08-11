# app/routers/booking.py
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from app.database import get_async_session
from app.models import Booking,User
from app.schemas.booking import BookingCreate, BookingOut
from sqlalchemy.exc import IntegrityError
router = APIRouter(prefix="/bookings", tags=["Booking"])

@router.post("/", response_model=BookingOut)
async def create_booking(payload: BookingCreate, db: AsyncSession = Depends(get_async_session)):
    # 1) 確認 user 存在
    user_exists = await db.execute(select(User.id).where(User.id == payload.user_id))
    if user_exists.scalar() is None:
        raise HTTPException(status_code=400, detail="User not found")

    # 2) 先查是否已被預約（應用層檢查）
    dup = await db.execute(
        select(Booking.id).where(
            Booking.date == payload.date,
            Booking.time_slot == payload.time_slot
        )
    )
    if dup.scalar() is not None:
        raise HTTPException(status_code=409, detail="Time slot already booked")

    # 3) 寫入並以 DB 唯一鍵當第二層保護
    booking = Booking(**payload.dict())
    db.add(booking)
    try:
        await db.commit()
        await db.refresh(booking)
    except IntegrityError:
        await db.rollback()
        raise HTTPException(status_code=409, detail="Time slot already booked")
    return booking

@router.get("/", response_model=list[BookingOut])
async def list_bookings(db: AsyncSession = Depends(get_async_session)):
    result = await db.execute(select(Booking))
    return result.scalars().all()