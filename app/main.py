# app/main.py
from fastapi import FastAPI
from contextlib import asynccontextmanager
from sqlalchemy.ext.asyncio import AsyncEngine
# app/main.py
from fastapi import FastAPI
from contextlib import asynccontextmanager
from app.routers import booking
from app.database import engine, Base
from sqlalchemy import text
from app.routers import booking, user  # Import user router


@asynccontextmanager
async def lifespan(app: FastAPI):
    # 啟動時執行
    # async with engine.begin() as conn:
        # print("✅ 連接資料庫成功，正在建立資料表...")
        # await conn.run_sync(Base.metadata.create_all) # 已加入 Alembic做migration管理了，不需要自動建立資料表以免與 Alembic 衝突
        # 額外列出資料表
        # result = await conn.execute(text("SELECT table_name FROM information_schema.tables WHERE table_schema = 'public';"))
        # tables = result.fetchall()
        # print("📦 資料表清單：", tables)

    yield  # FastAP I 啟動完畢，此後開始處理請求

    # 關閉時可做資源釋放（可選）

# 建立 app 實例，使用 lifespan
app = FastAPI(title="寵物旅館 Booking API", lifespan=lifespan)

# 路由註冊
app.include_router(user.router) # 註冊 user 路由
app.include_router(booking.router) # 註冊 booking 路由

