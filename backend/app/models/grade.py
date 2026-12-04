from sqlalchemy import Column, Integer, String, Numeric, ForeignKey, CheckConstraint, UniqueConstraint
from sqlalchemy.orm import relationship
from app.database.session import Base


class GradeModel(Base):
    __tablename__ = "grade"

    grade_id = Column(Integer, primary_key=True, autoincrement=True)
    enrollment_id = Column(Integer, ForeignKey("enrollment.enrollment_id", ondelete="CASCADE"), unique=True, nullable=False)
    score = Column(Numeric(5, 2), nullable=False)
    letter_grade = Column(String(5), nullable=True)
    grade_points = Column(Numeric(4, 2), nullable=True)

    enrollment = relationship("EnrollmentModel", back_populates="grade", uselist=False)
    student = relationship("StudentModel", back_populates="grades", viewonly=True)

    __table_args__ = (
        UniqueConstraint("enrollment_id", name="grade_enrollment_id_key"),
        CheckConstraint("score >= 0 AND score <= 100", name="grade_score_check"),
        CheckConstraint("grade_points >= 0 AND grade_points <= 4", name="grade_grade_points_check"),
    )