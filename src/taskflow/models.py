"""Pydantic-схеми API (відповідають components.schemas контракту OpenAPI)."""
from enum import Enum

from pydantic import BaseModel, Field, model_validator


class Status(str, Enum):
    todo = "todo"
    in_progress = "in_progress"
    done = "done"


class TaskCreate(BaseModel):
    title: str = Field(min_length=1, max_length=200, examples=["Підготувати звіт ЛР10"])
    description: str = Field(default="", max_length=2000)
    priority: int = Field(default=3, ge=1, le=5)


class TaskUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=200)
    description: str | None = Field(default=None, max_length=2000)
    status: Status | None = None
    priority: int | None = Field(default=None, ge=1, le=5)

    @model_validator(mode="after")
    def _no_explicit_nulls(self):
        """Контракт не дозволяє null: поле або передається зі значенням, або не передається."""
        nulls = [f for f in self.model_fields_set if getattr(self, f) is None]
        if nulls:
            raise ValueError(f"fields must not be null: {', '.join(sorted(nulls))}")
        return self


class Task(BaseModel):
    id: int
    title: str
    description: str
    status: Status
    priority: int
    created_at: str


class Error(BaseModel):
    code: str
    message: str
