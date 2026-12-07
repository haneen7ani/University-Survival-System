
from pydantic import BaseModel, ConfigDict
from datetime import datetime
from typing import Optional


class TaskBase(BaseModel):
    title: str
    course_name: Optional[str] = None
    task_type: Optional[str] = None
    status: Optional[str] = "pending"
    priority: Optional[str] = None
    due_date: Optional[datetime] = None
    is_completed: bool = False


class TaskCreate(TaskBase):
    pass


class TaskUpdate(BaseModel):
    title: Optional[str] = None
    course_name: Optional[str] = None
    task_type: Optional[str] = None
    status: Optional[str] = None
    priority: Optional[str] = None
    due_date: Optional[datetime] = None
    is_completed: Optional[bool] = None


class TaskRead(TaskBase):
    task_id: int
    student_id: int

    model_config = ConfigDict(from_attributes=True)
