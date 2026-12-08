"""密码哈希 + JWT 鉴权。

设计取舍（答辩会问）：
1. 密码用 bcrypt 加盐慢哈希，不存明文、不用 MD5（MD5 可以被彩虹表秒破）。
2. token 放请求头 Authorization: Bearer xxx，不放 URL（URL 会进日志和 Referer）。
3. 缺 token 返回 401 而不是 403，前端一看到 401 就跳登录页。
"""

from datetime import datetime, timedelta, timezone
from typing import Optional

import bcrypt
import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlmodel import Session

from app.config import SECRET_KEY, TOKEN_EXPIRE_MINUTES
from app.db import get_session
from app.models import User

ALGORITHM = "HS256"

# auto_error=False：缺少 token 时不抛 403，改为自己抛 401，语义更准
bearer_scheme = HTTPBearer(auto_error=False)


def hash_password(raw: str) -> str:
    return bcrypt.hashpw(raw.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")


def verify_password(raw: str, hashed: str) -> bool:
    try:
        return bcrypt.checkpw(raw.encode("utf-8"), hashed.encode("utf-8"))
    except ValueError:
        return False


def create_access_token(user_id: int) -> str:
    payload = {
        "sub": str(user_id),
        "exp": datetime.now(timezone.utc) + timedelta(minutes=TOKEN_EXPIRE_MINUTES),
    }
    return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)


def get_current_user(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(bearer_scheme),
    session: Session = Depends(get_session),
) -> User:
    unauthorized = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="未登录或登录已过期",
        headers={"WWW-Authenticate": "Bearer"},
    )
    if credentials is None:
        raise unauthorized

    try:
        payload = jwt.decode(credentials.credentials, SECRET_KEY, algorithms=[ALGORITHM])
        user_id = int(payload["sub"])
    except (jwt.PyJWTError, KeyError, ValueError):
        raise unauthorized

    user = session.get(User, user_id)
    if user is None:
        raise unauthorized
    return user
