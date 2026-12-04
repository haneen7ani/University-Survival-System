from pydantic import BaseModel, ConfigDict


class CoursePrerequisiteBase(BaseModel):
    prerequisite_course_id: int
    course_id: int


class CoursePrerequisiteCreate(CoursePrerequisiteBase):
    pass


class CoursePrerequisiteRead(CoursePrerequisiteBase):
    model_config = ConfigDict(from_attributes=True)