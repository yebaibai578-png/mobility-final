"""请求/响应的数据形状（Pydantic）。校验规则写在这里，不属于业务逻辑。"""

from datetime import date
from typing import Literal, Optional

from pydantic import BaseModel, Field


# ---------- 认证 ----------
class RegisterIn(BaseModel):
    username: str = Field(min_length=2, max_length=32)
    password: str = Field(min_length=6, max_length=64)


class LoginIn(BaseModel):
    username: str
    password: str


class TokenOut(BaseModel):
    access_token: str
    token_type: str = "bearer"


class UserOut(BaseModel):
    id: int
    username: str
    daily_minutes: int


class UserPatchIn(BaseModel):
    daily_minutes: int = Field(ge=30, le=720)


# ---------- 考试 ----------
class ExamIn(BaseModel):
    name: str = Field(min_length=1, max_length=50)
    exam_date: date
    note: str = Field(default="", max_length=200)


class ExamOut(ExamIn):
    id: int


# ---------- 科目 ----------
class SubjectCreateIn(BaseModel):
    exam_id: int
    name: str = Field(min_length=1, max_length=50)
    weight: int = Field(default=3, ge=1, le=5)
    total_minutes: int = Field(default=600, ge=0, le=100000)


class SubjectUpdateIn(BaseModel):
    name: str = Field(min_length=1, max_length=50)
    weight: int = Field(default=3, ge=1, le=5)
    total_minutes: int = Field(default=600, ge=0, le=100000)


class SubjectOut(SubjectUpdateIn):
    id: int
    exam_id: int


# ---------- 任务 ----------
class TaskOut(BaseModel):
    id: int
    subject_id: int
    subject_name: str
    plan_date: date
    minutes: int
    actual_minutes: Optional[int] = None
    status: str


class TaskPatchIn(BaseModel):
    status: Optional[Literal["todo", "part", "done"]] = None
    plan_date: Optional[date] = None
    actual_minutes: Optional[int] = Field(default=None, ge=0, le=1440)


class GenerateOut(BaseModel):
    created: int


# ---------- 统计与预测 ----------
class SubjectStat(BaseModel):
    subject_id: int
    subject_name: str
    done_minutes: int
    total_minutes: int
    rate: float


class StatsOut(BaseModel):
    total_done_minutes: int
    total_plan_minutes: int
    completion_rate: float
    subjects: list[SubjectStat]


class ForecastOut(BaseModel):
    speed_minutes_per_day: int
    remaining_minutes: int
    days_needed: float
    days_left: int
    on_track: bool
    message: str
