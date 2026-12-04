from pydantic import BaseModel, ConfigDict
from datetime import datetime
from typing import Optional


class StudyPlanBase(BaseModel):
    student_id: int
    semester_id: int


class StudyPlanCreate(StudyPlanBase):
    pass


class StudyPlanUpdate(StudyPlanBase):
    student_id: Optional[int] = None
    semester_id: Optional[int] = None


class StudyPlanRead(StudyPlanBase):
    study_plan_id: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)