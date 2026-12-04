from pydantic import BaseModel, ConfigDict, Field
from typing import Optional


class CourseBase(BaseModel):
    code: str
    name: str
    credit_hour: Optional[int] = Field(default=None, gt=0)


class CourseCreate(CourseBase):
    pass


class CourseUpdate(CourseBase):
    code: Optional[str] = None
    name: Optional[str] = None
    credit_hour: Optional[int] = Field(default=None, gt=0)


class CourseRead(CourseBase):
    course_id: int

    model_config = ConfigDict(from_attributes=True)