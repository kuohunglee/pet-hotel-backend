from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.database import get_async_session
from app.models import User
from app.schemas.user import UserCreate, UserOut

router = APIRouter(prefix="/users", tags=["User"])

@router.post("/", response_model=UserOut)
async def create_user(payload: UserCreate, db: AsyncSession = Depends(get_async_session)):
    user = User(name=payload.name, phone=payload.phone)
    db.add(user)
    await db.commit()
    await db.refresh(user)
    return user

@router.get("/", response_model=list[UserOut])
async def list_users(db: AsyncSession = Depends(get_async_session)):
    result = await db.execute(select(User))
    return result.scalars().all()