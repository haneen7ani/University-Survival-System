from sqlalchemy import Column, Integer, String, ForeignKey, CheckConstraint
from sqlalchemy.orm import relationship
from app.database.session import Base


class CourseModel(Base):
    __tablename__ = "course"

    course_id = Column(Integer, primary_key=True, autoincrement=True)
    code = Column(String(30), unique=True, nullable=False, index=True)
    name = Column(String(150), nullable=False)
    credit_hour = Column(Integer)

    program_courses = relationship("ProgramCourseModel", back_populates="course")
    course_offerings = relationship("CourseOfferingModel", back_populates="course")
    required_for = relationship("CoursePrerequisiteModel", foreign_keys="CoursePrerequisiteModel.prerequisite_course_id", back_populates="prerequisite_course")
    prerequisites = relationship("CoursePrerequisiteModel", foreign_keys="CoursePrerequisiteModel.course_id", back_populates="course")
    study_plan_items = relationship("StudyPlanItemModel", back_populates="course")

    __table_args__ = (
        CheckConstraint("credit_hour > 0", name="course_credit_hour_check"),
    )