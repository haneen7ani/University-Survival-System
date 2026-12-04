from pydantic import BaseModel, ConfigDict, model_validator
from datetime import date
from typing import Optional


class SemesterBase(BaseModel):
    academic_year_id: int
    name: str
    start_date: date
    end_date: date

    @model_validator(mode="after")
    def check_dates(self):
        if self.end_date <= self.start_date:
            raise ValueError("end_date must be after start_date")
        return self


class SemesterCreate(SemesterBase):
    pass


class SemesterUpdate(BaseModel):
    academic_year_id: Optional[int] = None
    name: Optional[str] = None
    start_date: Optional[date] = None
    end_date: Optional[date] = None

    @model_validator(mode="after")
    def check_dates(self):
        if self.start_date and self.end_date and self.end_date <= self.start_date:
            raise ValueError("end_date must be after start_date")
        return self


class SemesterRead(SemesterBase):
    semester_id: int

    model_config = ConfigDict(from_attributes=True)