from pydantic import BaseModel, ConfigDict, Field
from typing import Optional


class ProgramCourseBase(BaseModel):
    program_id: int
    course_id: int
    study_year: int = Field(gt=0)
    is_required: bool = True


class ProgramCourseCreate(ProgramCourseBase):
    pass


class ProgramCourseUpdate(BaseModel):
    study_year: Optional[int] = Field(default=None, gt=0)
    is_required: Optional[bool] = None


class ProgramCourseRead(ProgramCourseBase):
    model_config = ConfigDict(from_attributes=True)