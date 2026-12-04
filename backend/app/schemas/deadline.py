from pydantic import BaseModel, ConfigDict
from datetime import datetime
from typing import Optional


class DeadlineBase(BaseModel):
    course_offering_id: int
    title: str
    due_date: datetime
    deadline_type: Optional[str] = None


class DeadlineCreate(DeadlineBase):
    pass


class DeadlineUpdate(DeadlineBase):
    course_offering_id: Optional[int] = None
    title: Optional[str] = None
    due_date: Optional[datetime] = None
    deadline_type: Optional[str] = None


class DeadlineRead(DeadlineBase):
    deadline_id: int

    model_config = ConfigDict(from_attributes=True)