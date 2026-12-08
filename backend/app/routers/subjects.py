"""科目接口：挂在 /api/subjects 下。"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel import Session, select

from app.db import get_session
from app.models import Exam, Subject, Task, User
from app.routers.exams import get_owned_exam
from app.schemas import SubjectCreateIn, SubjectOut, SubjectUpdateIn
from app.security import get_current_user

router = APIRouter()


def get_owned_subject(session: Session, subject_id: int, user_id: int) -> Subject:
    subject = session.get(Subject, subject_id)
    if subject is None or subject.user_id != user_id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="科目不存在")
    return subject


@router.get("", response_model=list[SubjectOut], summary="科目列表（可按考试过滤）")
def list_subjects(
    exam_id: int | None = None,
    session: Session = Depends(get_session),
    user: User = Depends(get_current_user),
):
    statement = select(Subject).where(Subject.user_id == user.id)
    if exam_id is not None:
        statement = statement.where(Subject.exam_id == exam_id)
    subjects = session.exec(statement).all()
    return [SubjectOut(**s.model_dump()) for s in subjects]


@router.post("", response_model=SubjectOut, status_code=status.HTTP_201_CREATED, summary="新增科目")
def create_subject(
    data: SubjectCreateIn,
    session: Session = Depends(get_session),
    user: User = Depends(get_current_user),
):
    # 先确认这场考试是自己的，否则任何人都能往别人的考试里塞科目
    get_owned_exam(session, data.exam_id, user.id)
    subject = Subject(user_id=user.id, **data.model_dump())
    session.add(subject)
    session.commit()
    session.refresh(subject)
    return SubjectOut(**subject.model_dump())


@router.put("/{subject_id}", response_model=SubjectOut, summary="修改科目")
def update_subject(
    subject_id: int,
    data: SubjectUpdateIn,
    session: Session = Depends(get_session),
    user: User = Depends(get_current_user),
):
    subject = get_owned_subject(session, subject_id, user.id)
    for key, value in data.model_dump().items():
        setattr(subject, key, value)
    session.add(subject)
    session.commit()
    session.refresh(subject)
    return SubjectOut(**subject.model_dump())


@router.delete("/{subject_id}", status_code=status.HTTP_204_NO_CONTENT, summary="删除科目")
def delete_subject(
    subject_id: int,
    session: Session = Depends(get_session),
    user: User = Depends(get_current_user),
):
    subject = get_owned_subject(session, subject_id, user.id)
    for task in session.exec(select(Task).where(Task.subject_id == subject.id)).all():
        session.delete(task)
    session.delete(subject)
    session.commit()
    return None
