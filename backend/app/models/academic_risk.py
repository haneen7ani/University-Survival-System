from sqlalchemy import Column, Integer, String, DateTime, Text, ForeignKey, UniqueConstraint
from sqlalchemy.orm import relationship
from datetime import datetime
from app.database.session import Base


class AcademicRiskModel(Base):
    __tablename__ = "academic_risk"

    risk_id = Column(Integer, primary_key=True, autoincrement=True)
    student_id = Column(Integer, ForeignKey("student.student_id", ondelete="CASCADE"), nullable=False)
    semester_id = Column(Integer, ForeignKey("semester.semester_id", ondelete="CASCADE"), nullable=False)
    risk_level = Column(String(30), nullable=True)
    detected_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    reason = Column(Text, nullable=True)

    student = relationship("StudentModel", back_populates="academic_risks")
    semester = relationship("SemesterModel", back_populates="academic_risks")

    __table_args__ = (
        UniqueConstraint("student_id", "semester_id", name="academic_risk_student_id_semester_id_key"),
    )