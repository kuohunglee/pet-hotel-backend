# migrations/env.py
import asyncio
from logging.config import fileConfig
import os

from sqlalchemy import pool
from sqlalchemy.engine import Connection
from sqlalchemy import text
from sqlalchemy.ext.asyncio import async_engine_from_config

from alembic import context

# 讀取 .env
from dotenv import load_dotenv
# 確保能 import 到 app 的模組
import sys
from pathlib import Path

# 專案根目錄（migrations 的上一層）確保能正確import models
ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

# 找到專案根目錄的路徑
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# 強制讀取根目錄的 .env

load_dotenv(os.path.join(BASE_DIR, ".env"))

# 這行會讓 Alembic 的 LOG 設定生效
config = context.config
if config.config_file_name is not None:
    fileConfig(config.config_file_name)

# 1) 取得 DB 連線字串（用你 app/.env 的 DATABASE_URL）
DATABASE_URL = os.getenv("DATABASE_URL")
if not DATABASE_URL:
    raise RuntimeError("DATABASE_URL not set in environment (.env).")

# 2) 注入到 alembic 的 config（讓 async_engine_from_config 可以拿到）
section = config.get_section(config.config_ini_section)
section["sqlalchemy.url"] = DATABASE_URL

# 3) 匯入你的 Base（確保路徑正確）
#    注意：一定要能 import 到 app.models 並拿到 Base，否則 autogenerate 會抓不到 models


import app.models as models               # ← 確保類別被定義（副作用）
from app.models import Base  # <-- 你的 SQLAlchemy Base
target_metadata = Base.metadata


def run_migrations_offline() -> None:
    """離線模式（很少用）。"""
    url = config.get_main_option("sqlalchemy.url")
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        compare_type=True,
        compare_server_default=True,
    )

    with context.begin_transaction():
        context.run_migrations()


def do_run_migrations(connection: Connection) -> None:
    """實際執行 migration 的同步函式。"""
    context.configure(
        connection=connection,
        target_metadata=target_metadata,
        compare_type=True,
        compare_server_default=True,
    )
    with context.begin_transaction():
        context.run_migrations()


async def run_migrations_online() -> None:
    """線上模式，使用 AsyncEngine。"""
    connectable = async_engine_from_config(
        section,
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )

    async with connectable.connect() as connection:
        # 重要：把 async 連線轉給同步的 migration 執行
        await connection.run_sync(do_run_migrations)

    await connectable.dispose()


def run_migrations() -> None:
    """根據模式呼叫對應方法。"""
    if context.is_offline_mode():
        run_migrations_offline()
    else:
        asyncio.run(run_migrations_online())


run_migrations()