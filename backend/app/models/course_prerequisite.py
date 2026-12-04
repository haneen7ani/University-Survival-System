from sqlalchemy import Column, Integer, ForeignKey, CheckConstraint
from sqlalchemy.orm import relationship
from app.database.session import Base


class CoursePrerequisiteModel(Base):
    __tablename__ = "course_prerequisite"

    prerequisite_course_id = Column(Integer, ForeignKey("course.course_id", ondelete="CASCADE"), primary_key=True)
    course_id = Column(Integer, ForeignKey("course.course_id", ondelete="CASCADE"), primary_key=True)

    prerequisite_course = relationship("CourseModel", foreign_keys=[prerequisite_course_id], back_populates="required_for")
    course = relationship("CourseModel", foreign_keys=[course_id], back_populates="prerequisites")

    __table_args__ = (
        CheckConstraint("prerequisite_course_id <> course_id", name="course_prerequisite_check"),
    )