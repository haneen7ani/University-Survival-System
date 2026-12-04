from sqlalchemy import Column, Integer, DateTime, ForeignKey, UniqueConstraint
from sqlalchemy.orm import relationship
from datetime import datetime
from app.database.session import Base


class StudyPlanModel(Base):
    __tablename__ = "study_plan"

    study_plan_id = Column(Integer, primary_key=True, autoincrement=True)
    student_id = Column(Integer, ForeignKey("student.student_id", ondelete="CASCADE"), nullable=False)
    semester_id = Column(Integer, ForeignKey("semester.semester_id", ondelete="CASCADE"), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    student = relationship("StudentModel", back_populates="study_plans")
    semester = relationship("SemesterModel", back_populates="study_plans")
    items = relationship("StudyPlanItemModel", back_populates="study_plan")

    __table_args__ = (
        UniqueConstraint("student_id", "semester_id", name="study_plan_student_id_semester_id_key"),
    )