"""统计与预测。数据全部来自数据库，不写死任何数字（对应 R3）。"""

from datetime import date, timedelta

from fastapi import APIRouter, Depends
from sqlmodel import Session, select

from app.db import get_session
from app.models import Exam, Subject, Task, User
from app.schemas import ForecastOut, StatsOut, SubjectStat
from app.security import get_current_user
from app.services import scheduler

router = APIRouter()


@router.get("/summary", response_model=StatsOut, summary="各科投入与完成率")
def summary(
    session: Session = Depends(get_session),
    user: User = Depends(get_current_user),
):
    subjects = session.exec(select(Subject).where(Subject.user_id == user.id)).all()
    done = scheduler.done_minutes(session, user.id)

    items: list[SubjectStat] = []
    total_done = 0
    total_plan = 0
    for subject in subjects:
        minutes = done.get(subject.id, 0)
        total_done += minutes
        total_plan += subject.total_minutes
        items.append(
            SubjectStat(
                subject_id=subject.id,
                subject_name=subject.name,
                done_minutes=minutes,
                total_minutes=subject.total_minutes,
                rate=round(minutes / subject.total_minutes, 3) if subject.total_minutes else 0.0,
            )
        )

    return StatsOut(
        total_done_minutes=total_done,
        total_plan_minutes=total_plan,
        completion_rate=round(total_done / total_plan, 3) if total_plan else 0.0,
        subjects=items,
    )


@router.get("/forecast", response_model=ForecastOut, summary="按当前速度预测考前能否复习完")
def forecast(
    session: Session = Depends(get_session),
    user: User = Depends(get_current_user),
):
    today = date.today()
    since = today - timedelta(days=6)  # 近 7 天（含今天）

    tasks = session.exec(select(Task).where(Task.user_id == user.id)).all()
    recent_minutes = 0
    for task in tasks:
        if since <= task.plan_date <= today and task.status in ("done", "part"):
            # 和统计口径一致：有实际时长就用实际，没有就用计划时长
            base = task.actual_minutes if task.actual_minutes is not None else task.minutes
            recent_minutes += base if task.status == "done" else base // 2
    speed = recent_minutes // 7

    done = scheduler.done_minutes(session, user.id)
    subjects = session.exec(select(Subject).where(Subject.user_id == user.id)).all()
    remaining = sum(max(s.total_minutes - done.get(s.id, 0), 0) for s in subjects)

    exams = session.exec(select(Exam).where(Exam.user_id == user.id)).all()
    upcoming = [e.exam_date for e in exams if e.exam_date >= today]
    days_left = (min(upcoming) - today).days if upcoming else 0

    if speed <= 0:
        days_needed = 999.0
        message = "最近 7 天还没有完成记录，先打卡几天再看预测"
        on_track = False
    else:
        days_needed = round(remaining / speed, 1)
        on_track = days_needed <= days_left
        if on_track:
            message = f"按当前速度还需 {days_needed} 天，距最近考试还有 {days_left} 天，来得及"
        else:
            gap = int((remaining - speed * days_left) / max(days_left, 1)) + 1
            message = (
                f"按当前速度还需 {days_needed} 天，只剩 {days_left} 天，"
                f"建议每天再多复习 {gap} 分钟"
            )

    return ForecastOut(
        speed_minutes_per_day=speed,
        remaining_minutes=remaining,
        days_needed=days_needed,
        days_left=days_left,
        on_track=on_track,
        message=message,
    )
