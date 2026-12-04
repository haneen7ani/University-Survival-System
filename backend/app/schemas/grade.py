from pydantic import BaseModel, ConfigDict,Field
from decimal import Decimal
from typing import Optional


class GradeBase(BaseModel):
    enrollment_id: int
    score: Optional[Decimal] = Field(default=None, ge=0, le=100)
    letter_grade: Optional[str] = Field(default=None, max_length=5)
    grade_points: Optional[Decimal] = Field(default=None, ge=0, le=4)


class GradeCreate(GradeBase):
    pass


class GradeUpdate(GradeBase):
    enrollment_id: Optional[int] = None
    score: Optional[Decimal] = Field(default=None, ge=0, le=100)
    letter_grade: Optional[str] = Field(default=None, max_length=5)
    grade_points: Optional[Decimal] = Field(default=None, ge=0, le=4)


class GradeRead(GradeBase):
    grade_id: int

    model_config = ConfigDict(from_attributes=True)