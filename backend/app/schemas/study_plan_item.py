from pydantic import BaseModel, ConfigDict,Field
from decimal import Decimal
from typing import Optional


class StudyPlanItemBase(BaseModel):
    study_plan_id: int
    course_id: int
    planned_hours: Optional[Decimal] = Field(default=None, ge=0)
    status: Optional[str] = None


class StudyPlanItemCreate(StudyPlanItemBase):
    pass


class StudyPlanItemUpdate(StudyPlanItemBase):
    study_plan_id: Optional[int] = None
    course_id: Optional[int] = None
    planned_hours: Optional[Decimal] = Field(default=None, ge=0)
    status: Optional[str] = None


class StudyPlanItemRead(StudyPlanItemBase):
    plan_item_id: int

    model_config = ConfigDict(from_attributes=True)