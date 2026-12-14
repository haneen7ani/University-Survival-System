from pydantic import BaseModel, ConfigDict
from typing import Optional


class CourseOfferingBase(BaseModel):
    course_id: int
    semester_id: int
    program_id: int


class CourseOfferingCreate(CourseOfferingBase):
    pass


class CourseOfferingUpdate(CourseOfferingBase):
    course_id: Optional[int] = None
    semester_id: Optional[int] = None
    program_id: Optional[int] = None


class CourseOfferingRead(CourseOfferingBase):
    course_offering_id: int

    model_config = ConfigDict(from_attributes=True)
    
    
class StudentCurriculumCourseRead(BaseModel):
    course_offering_id: int
    course_id: int
    code: str
    name: str
    credit_hour: Optional[int] = None
    semester_id: int
    is_required: bool
    is_enrolled: bool
    enrollment_status: Optional[str] = None
