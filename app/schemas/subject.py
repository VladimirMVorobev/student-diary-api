"""Схемы учебных предметов."""

from pydantic import BaseModel, ConfigDict, Field


class SubjectCreate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    name: str = Field(min_length=1, max_length=100)


class SubjectResponse(SubjectCreate):
    id: int
    owner_id: int

    model_config = ConfigDict(from_attributes=True)
