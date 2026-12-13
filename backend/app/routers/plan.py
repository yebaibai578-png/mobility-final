"""今日计划、生成/重排、任务状态。

注意：Python 3.10+ 才支持 `int | None` 这种写法，本项目要求 3.12/3.13。
"""

from datetime import date
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel import Session, select

from app.db import get_session
from app.models import Subject, Task, User
from app.schemas import GenerateOut, TaskOut, TaskPatchIn
from app.security import get_current_user
from app.services import scheduler

router = APIRouter()


def _to_task_out(session: Session, task: Task) -> TaskOut:
    """任务表只存 subject_id，展示时要把科目名拼进去。"""
    subject = session.get(Subject, task.subject_id)
    return TaskOut(
        id=task.id,
        subject_id=task.subject_id,
        subject_name=subject.name if subject else "（已删除）",
        plan_date=task.plan_date,
        minutes=task.minutes,
        actual_minutes=task.actual_minutes,
        status=task.status,
    )


@router.post("/generate", response_model=GenerateOut, summary="生成/重排计划（幂等）")
def generate(
    session: Session = Depends(get_session),
    user: User = Depends(get_current_user),
):
    created = scheduler.generate_plan(session, user)
    return GenerateOut(created=created)


@router.get("/today", response_model=list[TaskOut], summary="今日任务")
def today(
    session: Session = Depends(get_session),
    user: User = Depends(get_current_user),
):
    tasks = scheduler.today_tasks(session, user.id)
    return [_to_task_out(session, t) for t in tasks]


@router.patch("/tasks/{task_id}", response_model=TaskOut, summary="更新任务状态/日期")
def patch_task(
    task_id: int,
    data: TaskPatchIn,
    session: Session = Depends(get_session),
    user: User = Depends(get_current_user),
):
    task = session.get(Task, task_id)
    if task is None or task.user_id != user.id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="任务不存在")

    if data.status is not None:
        task.status = data.status
        if data.status == "todo":
            # 打回"未做"时清掉实际时长，避免统计里留着上次的脏数据
            task.actual_minutes = None
    if data.actual_minutes is not None:
        task.actual_minutes = data.actual_minutes
    if data.plan_date is not None:
        task.plan_date = data.plan_date

    session.add(task)
    session.commit()
    session.refresh(task)
    return _to_task_out(session, task)


@router.delete("/tasks/{task_id}", status_code=status.HTTP_204_NO_CONTENT, summary="删除任务")
def delete_task(
    task_id: int,
    session: Session = Depends(get_session),
    user: User = Depends(get_current_user),
):
    task = session.get(Task, task_id)
    if task is None or task.user_id != user.id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="任务不存在")
    session.delete(task)
    session.commit()
    return None
