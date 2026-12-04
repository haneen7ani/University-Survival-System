from pydantic import BaseModel, ConfigDict
from datetime import date
from typing import Optional


class AcademicYearBase(BaseModel):
    university_id: int
    name: str
    start_date: date
    end_date: date


class AcademicYearCreate(AcademicYearBase):
    pass


class AcademicYearUpdate(AcademicYearBase):
    university_id: Optional[int] = None
    name: Optional[str] = None
    start_date: Optional[date] = None
    end_date: Optional[date] = None


class AcademicYearRead(AcademicYearBase):
    academic_year_id: int

    model_config = ConfigDict(from_attributes=True)