"""Схемы оценок и статистики."""

from datetime import date

from pydantic import BaseModel, ConfigDict, Field


class GradeCreate(BaseModel):
    subject_id: int = Field(gt=0)
    value: int = Field(ge=1, le=10, strict=True)
    comment: str = Field(default="", max_length=500)


class GradeResponse(GradeCreate):
    id: int
    created_at: date

    model_config = ConfigDict(from_attributes=True)


class StatisticsResponse(BaseModel):
    count: int
    average: float | None
    minimum: int | None
    maximum: int | None
