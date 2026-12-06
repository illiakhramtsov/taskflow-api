"""Pydantic-схеми API (відповідають components.schemas контракту OpenAPI)."""
from datetime import date
from enum import Enum

from pydantic import BaseModel, Field, field_validator, model_validator


class Status(str, Enum):
    todo = "todo"
    in_progress = "in_progress"
    done = "done"


def _iso_date_only(value):
    """Контракт: due_date — рядок YYYY-MM-DD; числа (unix-time) не приймаються."""
    if value is not None and not isinstance(value, str):
        raise ValueError("due_date must be a string in YYYY-MM-DD format")
    return value


class TaskCreate(BaseModel):
    title: str = Field(min_length=1, max_length=200, examples=["Підготувати звіт ЛР10"])
    description: str = Field(default="", max_length=2000)
    priority: int = Field(default=3, ge=1, le=5)
    due_date: date | None = Field(default=None, description="Термін виконання, YYYY-MM-DD (RFC-001)")

    _check_due = field_validator("due_date", mode="before")(_iso_date_only)


class TaskUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=200)
    description: str | None = Field(default=None, max_length=2000)
    status: Status | None = None
    priority: int | None = Field(default=None, ge=1, le=5)
    due_date: date | None = Field(default=None, description="null прибирає дедлайн (RFC-001)")

    _check_due = field_validator("due_date", mode="before")(_iso_date_only)

    @model_validator(mode="after")
    def _no_explicit_nulls(self):
        """Контракт не дозволяє null: поле або передається зі значенням, або не передається."""
        nulls = [f for f in self.model_fields_set if getattr(self, f) is None and f != "due_date"]
        if nulls:
            raise ValueError(f"fields must not be null: {', '.join(sorted(nulls))}")
        return self


class Task(BaseModel):
    id: int
    title: str
    description: str
    status: Status
    priority: int
    due_date: date | None = None
    created_at: str


class Error(BaseModel):
    code: str
    message: str
