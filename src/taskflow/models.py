"""Pydantic-схеми API."""
from enum import Enum

from pydantic import BaseModel, Field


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
