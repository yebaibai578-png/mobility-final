"""排程算法（本项目的核心）。

思路（一句话）：今天该复习多少某科 = 每日可用时间 × (权重 × 该科剩余量) ÷ 所有科目同类乘积之和。
为什么用贪心而不用线性规划：约束少、每天都要滚动重排、结果能一眼解释；LP 要引求解器，
需求一变就得重解，答辩也讲不清。
"""

from datetime import date, timedelta
from typing import Optional

from sqlmodel import Session, select

from app.models import Exam, Subject, Task, User

# 部分完成按一半时间计入"已复习"，比全算完成保守，宁可多排一点
PARTIAL_FACTOR = 0.5


def done_minutes(session: Session, user_id: int) -> dict[int, int]:
    """统计每个科目已经复习了多少分钟。"""
    done: dict[int, int] = {}
    for task in session.exec(select(Task).where(Task.user_id == user_id)).all():
        if task.status == "done":
            done[task.subject_id] = done.get(task.subject_id, 0) + task.minutes
        elif task.status == "part":
            done[task.subject_id] = done.get(task.subject_id, 0) + int(task.minutes * PARTIAL_FACTOR)
    return done


def generate_plan(session: Session, user: User, today: Optional[date] = None) -> int:
    """重排"今天及以后"的计划，返回新建的任务数。已完成的任务不动。"""
    today = today or date.today()

    exams = {e.id: e for e in session.exec(select(Exam).where(Exam.user_id == user.id)).all()}
    subjects = [
        s
        for s in session.exec(select(Subject).where(Subject.user_id == user.id)).all()
        if s.exam_id in exams
    ]
    if not subjects:
        return 0

    # 幂等：先清掉"今天及以后 + 还没做"的旧计划，重复点生成不会翻倍
    stale = session.exec(
        select(Task).where(Task.user_id == user.id, Task.plan_date >= today, Task.status == "todo")
    ).all()
    for task in stale:
        session.delete(task)
    session.commit()

    done = done_minutes(session, user.id)
    remaining = {s.id: max(s.total_minutes - done.get(s.id, 0), 0) for s in subjects}

    last_day = max(exams[s.exam_id].exam_date for s in subjects)
    created = 0
    day = today

    while day <= last_day:
        # 只给"考试还没到"且"还有没复习完的部分"的科目排
        active = [s for s in subjects if remaining[s.id] > 0 and exams[s.exam_id].exam_date > day]
        if not active:
            day += timedelta(days=1)
            continue

        weight_sum = sum(s.weight * remaining[s.id] for s in active)

        for subject in active:
            share = user.daily_minutes * (subject.weight * remaining[subject.id]) / weight_sum
            minutes = int(share // 5 * 5)  # 取整到 5 分钟，任务看起来干净
            minutes = min(minutes, remaining[subject.id])
            if minutes <= 0:
                continue
            session.add(
                Task(user_id=user.id, subject_id=subject.id, plan_date=day, minutes=minutes)
            )
            remaining[subject.id] -= minutes
            created += 1

        day += timedelta(days=1)

    session.commit()
    return created


def today_tasks(session: Session, user_id: int, day: Optional[date] = None) -> list[Task]:
    day = day or date.today()
    return list(
        session.exec(
            select(Task)
            .where(Task.user_id == user_id, Task.plan_date == day)
            .order_by(Task.subject_id)
        ).all()
    )
