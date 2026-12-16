"""Эндпоинты электронного дневника."""

from fastapi import APIRouter, Depends, HTTPException, Response
from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.auth import get_current_user, get_db
from app.models import Grade, Subject, User
from app.schemas.subject import SubjectCreate, SubjectResponse
from app.schemas.grade import (
    GradeCreate,
    GradeResponse,
    StatisticsResponse,
)

router = APIRouter(tags=["Diary"])


async def find_subject(db, subject_id, owner_id):
    """Поиск предмета текущего пользователя."""
    result = await db.scalar(
        select(Subject).where(
            Subject.id == subject_id,
            Subject.owner_id == owner_id,
        )
    )
    if result is None:
        raise HTTPException(404, "Предмет не найден")
    return result


async def find_grade(db, grade_id, owner_id):
    """Поиск оценки текущего пользователя."""
    result = await db.scalar(
        select(Grade)
        .join(Subject, Grade.subject_id == Subject.id)
        .where(
            Grade.id == grade_id,
            Subject.owner_id == owner_id,
        )
    )
    if result is None:
        raise HTTPException(404, "Оценка не найдена")
    return result


@router.post(
    "/subjects",
    response_model=SubjectResponse,
    status_code=201,
)
async def create_subject(
    data: SubjectCreate,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    subject = Subject(name=data.name, owner_id=user.id)
    db.add(subject)
    await db.commit()
    await db.refresh(subject)
    return subject


@router.get("/subjects", response_model=list[SubjectResponse])
async def list_subjects(
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    result = await db.scalars(
        select(Subject)
        .where(Subject.owner_id == user.id)
        .order_by(Subject.id)
    )
    return result.all()


@router.get(
    "/subjects/{subject_id}",
    response_model=SubjectResponse,
)
async def get_subject(
    subject_id: int,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    return await find_subject(db, subject_id, user.id)


@router.put(
    "/subjects/{subject_id}",
    response_model=SubjectResponse,
)
async def update_subject(
    subject_id: int,
    data: SubjectCreate,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    subject = await find_subject(db, subject_id, user.id)
    subject.name = data.name
    await db.commit()
    await db.refresh(subject)
    return subject


@router.delete("/subjects/{subject_id}", status_code=204)
async def delete_subject(
    subject_id: int,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    subject = await find_subject(db, subject_id, user.id)

    await db.execute(
        delete(Grade).where(Grade.subject_id == subject.id)
    )
    await db.delete(subject)
    await db.commit()
    return Response(status_code=204)


@router.post(
    "/grades",
    response_model=GradeResponse,
    status_code=201,
)
async def create_grade(
    data: GradeCreate,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    await find_subject(db, data.subject_id, user.id)
    grade = Grade(**data.model_dump())
    db.add(grade)
    await db.commit()
    await db.refresh(grade)
    return grade


@router.get("/grades", response_model=list[GradeResponse])
async def list_grades(
    subject_id: int | None = None,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    query = (
        select(Grade)
        .join(Subject, Grade.subject_id == Subject.id)
        .where(Subject.owner_id == user.id)
    )

    if subject_id is not None:
        await find_subject(db, subject_id, user.id)
        query = query.where(Grade.subject_id == subject_id)

    result = await db.scalars(query.order_by(Grade.id))
    return result.all()


@router.get("/grades/{grade_id}", response_model=GradeResponse)
async def get_grade(
    grade_id: int,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    return await find_grade(db, grade_id, user.id)


@router.put("/grades/{grade_id}", response_model=GradeResponse)
async def update_grade(
    grade_id: int,
    data: GradeCreate,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    grade = await find_grade(db, grade_id, user.id)
    await find_subject(db, data.subject_id, user.id)

    grade.subject_id = data.subject_id
    grade.value = data.value
    grade.comment = data.comment

    await db.commit()
    await db.refresh(grade)
    return grade


@router.delete("/grades/{grade_id}", status_code=204)
async def delete_grade(
    grade_id: int,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    grade = await find_grade(db, grade_id, user.id)
    await db.delete(grade)
    await db.commit()
    return Response(status_code=204)


@router.get("/statistics", response_model=StatisticsResponse)
async def get_statistics(
    subject_id: int | None = None,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    """Расчёт статистики успеваемости."""
    query = (
        select(Grade.value)
        .join(Subject, Grade.subject_id == Subject.id)
        .where(Subject.owner_id == user.id)
    )

    if subject_id is not None:
        await find_subject(db, subject_id, user.id)
        query = query.where(Grade.subject_id == subject_id)

    result = await db.scalars(query)
    values = result.all()

    return StatisticsResponse(
        count=len(values),
        average=round(sum(values) / len(values), 2)
        if values else None,
        minimum=min(values) if values else None,
        maximum=max(values) if values else None,
    )
