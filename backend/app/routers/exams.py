"""考试相关的接口：列表 / 新增 / 详情 / 修改 / 删除。

所有查询都带 user_id 条件——只能看到自己的数据。越权时返回 404 而不是 403，
这样不会暴露"这条记录存在但不属于你"。
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel import Session, select

from app.db import get_session
from app.models import Exam, Subject, Task, User
from app.schemas import ExamIn, ExamOut, SubjectOut
from app.security import get_current_user

router = APIRouter()


def get_owned_exam(session: Session, exam_id: int, user_id: int) -> Exam:
    """取考试并校验归属，不存在或不属于当前用户都抛 404。"""
    exam = session.get(Exam, exam_id)
    if exam is None or exam.user_id != user_id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="考试不存在")
    return exam


@router.get("", response_model=list[ExamOut], summary="考试列表")
def list_exams(
    session: Session = Depends(get_session),
    user: User = Depends(get_current_user),
):
    exams = session.exec(
        select(Exam).where(Exam.user_id == user.id).order_by(Exam.exam_date)
    ).all()
    return [ExamOut(**e.model_dump()) for e in exams]


@router.post("", response_model=ExamOut, status_code=status.HTTP_201_CREATED, summary="新增考试")
def create_exam(
    data: ExamIn,
    session: Session = Depends(get_session),
    user: User = Depends(get_current_user),
):
    exam = Exam(user_id=user.id, **data.model_dump())
    session.add(exam)
    session.commit()
    session.refresh(exam)
    return ExamOut(**exam.model_dump())


@router.get("/{exam_id}", response_model=ExamOut, summary="考试详情")
def get_exam(
    exam_id: int,
    session: Session = Depends(get_session),
    user: User = Depends(get_current_user),
):
    exam = get_owned_exam(session, exam_id, user.id)
    return ExamOut(**exam.model_dump())


@router.put("/{exam_id}", response_model=ExamOut, summary="修改考试")
def update_exam(
    exam_id: int,
    data: ExamIn,
    session: Session = Depends(get_session),
    user: User = Depends(get_current_user),
):
    exam = get_owned_exam(session, exam_id, user.id)
    for key, value in data.model_dump().items():
        setattr(exam, key, value)
    session.add(exam)
    session.commit()
    session.refresh(exam)
    return ExamOut(**exam.model_dump())


@router.delete("/{exam_id}", status_code=status.HTTP_204_NO_CONTENT, summary="删除考试")
def delete_exam(
    exam_id: int,
    session: Session = Depends(get_session),
    user: User = Depends(get_current_user),
):
    exam = get_owned_exam(session, exam_id, user.id)

    # 级联清理：先删该考试下所有科目的任务，再删科目，最后删考试
    subject_ids = [
        s.id for s in session.exec(select(Subject).where(Subject.exam_id == exam.id)).all()
    ]
    if subject_ids:
        for task in session.exec(select(Task).where(Task.subject_id.in_(subject_ids))).all():
            session.delete(task)
        for subject in session.exec(select(Subject).where(Subject.id.in_(subject_ids))).all():
            session.delete(subject)

    session.delete(exam)
    session.commit()
    return None


@router.get("/{exam_id}/subjects", response_model=list[SubjectOut], summary="该考试下的科目")
def list_subjects_of_exam(
    exam_id: int,
    session: Session = Depends(get_session),
    user: User = Depends(get_current_user),
):
    exam = get_owned_exam(session, exam_id, user.id)
    subjects = session.exec(select(Subject).where(Subject.exam_id == exam.id)).all()
    return [SubjectOut(**s.model_dump()) for s in subjects]
