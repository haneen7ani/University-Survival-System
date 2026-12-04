from sqlalchemy import Column, Integer, ForeignKey, UniqueConstraint
from sqlalchemy.orm import relationship
from app.database.session import Base


class StudentProgressModel(Base):
    __tablename__ = "student_progress"

    student_id = Column(Integer, ForeignKey("student.student_id", ondelete="CASCADE"), primary_key=True)
    total_xp = Column(Integer, default=0, nullable=False)
    level = Column(Integer, default=1, nullable=False)
    current_streak = Column(Integer, default=0, nullable=False)

    student = relationship("StudentModel", back_populates="progress")

    __table_args__ = (
        UniqueConstraint("student_id", name="student_progress_pkey"),
    )