
from pydantic import BaseModel, ConfigDict
from typing import Optional


class EnrollmentBase(BaseModel):
    student_id: int
    course_offering_id: int
    status: str


class EnrollmentCreate(EnrollmentBase):
    pass


class StudentEnrollmentCreate(BaseModel):
    course_offering_id: int


class EnrollmentUpdate(BaseModel):
    student_id: Optional[int] = None
    course_offering_id: Optional[int] = None
    status: Optional[str] = None


class EnrollmentRead(EnrollmentBase):
    enrollment_id: int

    model_config = ConfigDict(from_attributes=True)
