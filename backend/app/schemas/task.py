from pydantic import BaseModel, ConfigDict
from datetime import datetime
from typing import Optional


class TaskBase(BaseModel):
    student_id: int
    title: str
    status: Optional[str] = None
    priority: Optional[str] = None
    due_date: Optional[datetime] = None


class TaskCreate(TaskBase):
    pass


class TaskUpdate(TaskBase):
    student_id: Optional[int] = None
    title: Optional[str] = None
    status: Optional[str] = None
    priority: Optional[str] = None
    due_date: Optional[datetime] = None


class TaskRead(TaskBase):
    task_id: int

    model_config = ConfigDict(from_attributes=True)