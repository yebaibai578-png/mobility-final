"""数据表定义：一个类就是一张表，字段就是列。"""

from datetime import date, datetime, timezone
from typing import Optional

from sqlmodel import Field, SQLModel


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


class User(SQLModel, table=True):
    __tablename__ = "users"

    id: Optional[int] = Field(default=None, primary_key=True)
    username: str = Field(index=True, unique=True, max_length=32)
    password_hash: str  # 只存 bcrypt 哈希，绝不存明文
    daily_minutes: int = Field(default=120, ge=30, le=720)  # 每天可用复习分钟
    created_at: datetime = Field(default_factory=utcnow)


class Exam(SQLModel, table=True):
    """一场考试，比如"高等数学 12-25"。"""

    __tablename__ = "exams"

    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: int = Field(foreign_key="users.id", index=True)
    name: str = Field(max_length=50)
    exam_date: date
    note: str = Field(default="", max_length=200)
    created_at: datetime = Field(default_factory=utcnow)


class Subject(SQLModel, table=True):
    """考试下面的科目/章节，带权重和需要复习的总分钟数。"""

    __tablename__ = "subjects"

    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: int = Field(foreign_key="users.id", index=True)
    exam_id: int = Field(foreign_key="exams.id", index=True)
    name: str = Field(max_length=50)
    weight: int = Field(default=3, ge=1, le=5)  # 1 最不重要，5 最重要
    total_minutes: int = Field(default=600, ge=0)  # 预计要花多少分钟复习


class Task(SQLModel, table=True):
    """排到某一天的一个复习任务。status: todo 未做 / part 部分完成 / done 完成。"""

    __tablename__ = "tasks"

    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: int = Field(foreign_key="users.id", index=True)
    subject_id: int = Field(foreign_key="subjects.id", index=True)
    plan_date: date = Field(index=True)
    minutes: int = Field(ge=0)  # 计划时长
    # 实际做了多少分钟：可空。空 = 没记录，统计时退回用计划时长
    actual_minutes: Optional[int] = Field(default=None, ge=0)
    status: str = Field(default="todo", max_length=10)
    created_at: datetime = Field(default_factory=utcnow)
