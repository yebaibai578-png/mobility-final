"""注册 / 登录 / 当前用户。"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel import Session, select

from app.db import get_session
from app.models import User
from app.schemas import LoginIn, RegisterIn, TokenOut, UserOut, UserPatchIn
from app.security import create_access_token, get_current_user, hash_password, verify_password

router = APIRouter()


@router.post("/register", response_model=TokenOut, status_code=status.HTTP_201_CREATED, summary="注册")
def register(data: RegisterIn, session: Session = Depends(get_session)):
    exists = session.exec(select(User).where(User.username == data.username)).first()
    if exists is not None:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="用户名已存在")

    user = User(username=data.username, password_hash=hash_password(data.password))
    session.add(user)
    session.commit()
    session.refresh(user)
    return TokenOut(access_token=create_access_token(user.id))


@router.post("/login", response_model=TokenOut, summary="登录")
def login(data: LoginIn, session: Session = Depends(get_session)):
    user = session.exec(select(User).where(User.username == data.username)).first()
    # 用户名不存在和密码错误给同一句话，避免被枚举账号
    if user is None or not verify_password(data.password, user.password_hash):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="用户名或密码错误")
    return TokenOut(access_token=create_access_token(user.id))


@router.get("/me", response_model=UserOut, summary="当前登录用户")
def me(current: User = Depends(get_current_user)):
    return UserOut(id=current.id, username=current.username, daily_minutes=current.daily_minutes)


@router.put("/me", response_model=UserOut, summary="修改个人设置（每日可用时长）")
def update_me(
    data: UserPatchIn,
    session: Session = Depends(get_session),
    current: User = Depends(get_current_user),
):
    current.daily_minutes = data.daily_minutes
    session.add(current)
    session.commit()
    session.refresh(current)
    return UserOut(id=current.id, username=current.username, daily_minutes=current.daily_minutes)
