"""应用配置管理"""

from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv

# 项目根目录
BASE_DIR = Path(__file__).resolve().parent.parent
ENV_FILE = BASE_DIR / ".env"

if ENV_FILE.exists():
    load_dotenv(ENV_FILE)


class Settings:
    # ---- Database ----
    DATABASE_URL: str = os.getenv(
        "DATABASE_URL",
        f"sqlite+aiosqlite:///{BASE_DIR}/tasks.db",
    )

    # ---- LLM API ----
    LLM_API_KEY: str = os.getenv("LLM_API_KEY", "")
    LLM_BASE_URL: str = os.getenv("LLM_BASE_URL", "https://api.deepseek.com")
    LLM_MODEL: str = os.getenv("LLM_MODEL", "deepseek-chat")

    # ---- Collector (第三方数据API) ----
    COLLECTOR_API_KEY: str = os.getenv("COLLECTOR_API_KEY", "")
    COLLECTOR_BASE_URL: str = os.getenv("COLLECTOR_BASE_URL", "")

    # ---- OpenSource Collector (自部署开源API) ----
    OPENSOURCE_COLLECTOR_URL: str = os.getenv("OPENSOURCE_COLLECTOR_URL", "")

    # ---- App ----
    APP_TITLE: str = "抖音账号内容蒸馏工具"
    APP_VERSION: str = "0.1.0"
    DEBUG: bool = os.getenv("DEBUG", "true").lower() == "true"


settings = Settings()
