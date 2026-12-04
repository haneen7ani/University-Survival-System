from pydantic import BaseModel, ConfigDict
from datetime import datetime
from typing import Optional


class AcademicRiskBase(BaseModel):
    student_id: int
    semester_id: int
    risk_level: Optional[str] = None
    reason: Optional[str] = None


class AcademicRiskCreate(AcademicRiskBase):
    pass


class AcademicRiskUpdate(AcademicRiskBase):
    student_id: Optional[int] = None
    semester_id: Optional[int] = None
    risk_level: Optional[str] = None
    reason: Optional[str] = None


class AcademicRiskRead(AcademicRiskBase):
    risk_id: int
    detected_at: datetime

    model_config = ConfigDict(from_attributes=True)