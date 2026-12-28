"""灌演示数据：python seed.py

会建一个账号 demo / 123456，三门考试、若干科目、前 5 天的完成记录，
然后自动排好之后的计划。现场演示前跑一次就有数据，不用空着页面讲。
"""

from datetime import date, timedelta
import sys

from sqlmodel import Session, select

from app.db import engine, init_db
from app.models import Exam, Subject, Task, User
from app.security import hash_password
from app.services.scheduler import generate_plan

TODAY = date.today()


def main() -> None:
    # Windows 控制台默认 GBK，输出中文会乱码
    if sys.stdout.encoding and sys.stdout.encoding.lower() != "utf-8":
        sys.stdout.reconfigure(encoding="utf-8")

    init_db()

    with Session(engine) as session:
        if session.exec(select(User).where(User.username == "demo")).first():
            print("demo 用户已存在，跳过（想重来就删掉 backend/app.db 再跑一次）")
            return

        user = User(username="demo", password_hash=hash_password("123456"), daily_minutes=180)
        session.add(user)
        session.commit()
        session.refresh(user)

        exams = [
            # 考试日期留足提前量（当天 +16/+24/+32 天），
            # 避免演示当天临近考试或过期；最近一场仍小于 17.1 天，
            # 预测页会继续显示“有点紧”和建议每天增加的分钟数。
            ("高等数学", TODAY + timedelta(days=16), "闭卷，第 1-7 章"),
            ("线性代数", TODAY + timedelta(days=24), "开卷，带计算器"),
            ("大学英语", TODAY + timedelta(days=32), "含听力"),
        ]
        subjects_data = [
            ("高数·微分方程", 5, 300),
            ("高数·级数", 4, 240),
            ("线代·特征值", 3, 180),
            ("线代·二次型", 3, 150),
            ("英语·听力", 4, 90),
            ("英语·写作", 2, 60),
        ]

        exam_objs = []
        for name, exam_date, note in exams:
            exam = Exam(user_id=user.id, name=name, exam_date=exam_date, note=note)
            session.add(exam)
            exam_objs.append(exam)
        session.commit()
        for exam in exam_objs:
            session.refresh(exam)

        subject_objs: list[Subject] = []
        for index, (name, weight, total) in enumerate(subjects_data):
            # 前两个科目属于高数，接着两个属于线代，最后两个属于英语
            exam = exam_objs[min(index * len(exam_objs) // len(subjects_data), len(exam_objs) - 1)]
            subject = Subject(
                user_id=user.id, exam_id=exam.id, name=name, weight=weight, total_minutes=total
            )
            session.add(subject)
            subject_objs.append(subject)
        session.commit()
        for subject in subject_objs:
            session.refresh(subject)

        # 造 5 天历史完成记录，让"近 7 天速度"和趋势图有东西可看
        for days_ago in range(5, 0, -1):
            day = TODAY - timedelta(days=days_ago)
            session.add(
                Task(
                    user_id=user.id,
                    subject_id=subject_objs[0].id,
                    plan_date=day,
                    minutes=40,
                    status="done",
                )
            )
            session.add(
                Task(
                    user_id=user.id,
                    subject_id=subject_objs[2].id,
                    plan_date=day,
                    minutes=20,
                    status="done",
                )
            )
        session.commit()

        created = generate_plan(session, user)
        print(f"完成：demo / 123456，{len(subject_objs)} 个科目，排了 {created} 个任务")


if __name__ == "__main__":
    main()
