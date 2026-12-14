
from pydantic import BaseModel, ConfigDict, Field
from datetime import datetime
from typing import Optional


class DeadlineBase(BaseModel):
    course_offering_id: int = Field(gt=0)
    title: str = Field(min_length=1, max_length=200)
    due_date: datetime
    deadline_type: Optional[str] = Field(default=None, max_length=50)


class DeadlineCreate(DeadlineBase):
    pass


class DeadlineUpdate(BaseModel):
    course_offering_id: Optional[int] = Field(default=None, gt=0)
    title: Optional[str] = Field(default=None, min_length=1, max_length=200)
    due_date: Optional[datetime] = None
    deadline_type: Optional[str] = Field(default=None, max_length=50)


class DeadlineRead(DeadlineBase):
    deadline_id: int

    model_config = ConfigDict(from_attributes=True)
