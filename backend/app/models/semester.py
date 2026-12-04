from sqlalchemy import Column, Integer, String, Date, ForeignKey, CheckConstraint
from sqlalchemy.orm import relationship
from app.database.session import Base


class SemesterModel(Base):
    __tablename__ = "semester"

    semester_id = Column(Integer, primary_key=True, autoincrement=True)
    academic_year_id = Column(Integer, ForeignKey("academic_year.academic_year_id", ondelete="CASCADE"), nullable=False)
    name = Column(String(50), nullable=False)
    start_date = Column(Date, nullable=False)
    end_date = Column(Date, nullable=False)

    academic_year = relationship("AcademicYearModel", back_populates="semesters")
    course_offerings = relationship("CourseOfferingModel", back_populates="semester")
    study_plans = relationship("StudyPlanModel", back_populates="semester")
    academic_risks = relationship("AcademicRiskModel", back_populates="semester")

    __table_args__ = (
        CheckConstraint("start_date < end_date", name="semester_check"),
    )