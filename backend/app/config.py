"""全局配置：从环境变量读取，密钥不写死在代码里（对应 R6）。"""

import os
from pathlib import Path

from dotenv import load_dotenv

# backend/ 目录的绝对路径
BASE_DIR = Path(__file__).resolve().parent.parent

# 读取 backend/.env（文件不存在也不会报错，直接用默认值）
load_dotenv(BASE_DIR / ".env")

SECRET_KEY = os.getenv("SECRET_KEY", "dev-secret-key-change-me")
TOKEN_EXPIRE_MINUTES = int(os.getenv("TOKEN_EXPIRE_MINUTES", "10080"))  # 7 天

# SQLite 路径要转成 POSIX 风格，否则 Windows 反斜杠会让 SQLAlchemy 解析出错
_default_db = (BASE_DIR / "app.db").as_posix()
DATABASE_URL = os.getenv("DATABASE_URL") or f"sqlite:///{_default_db}"
