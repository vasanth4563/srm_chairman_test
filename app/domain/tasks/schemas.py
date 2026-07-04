from datetime import date, datetime

from pydantic import BaseModel


class TaskOut(BaseModel):
    id: str
    title: str
    category: str
    subcategory: str | None
    status: str
    assignedTo: str | None
    priority: str | None
    dueDate: date | None
    repeat: str


class ToggleRequest(BaseModel):
    status: str


class VoiceMessageOut(BaseModel):
    id: str
    user: str | None
    file_url: str
    created_at: datetime


class CreateTaskRequest(BaseModel):
    title: str
    category: str
    subcategory: str | None = "Daily Routine"
    assigned_to_username: str | None = None
    priority: str = "medium"
    due_date: date | None = None
    repeat: str = "none"


class DayStatsOut(BaseModel):
    day: str
    date: date
    total: int
    completed: int
    rate: int
