
from pydantic import BaseModel, ConfigDict, Field
from datetime import datetime
from typing import Optional


class StudyPlanBase(BaseModel):
    student_id: int
    semester_id: int


class StudyPlanCreate(StudyPlanBase):
    pass


class StudyPlanUpdate(BaseModel):
    semester_id: Optional[int] = Field(default=None, gt=0)


class StudyPlanRead(StudyPlanBase):
    study_plan_id: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
