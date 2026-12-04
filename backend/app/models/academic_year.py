from sqlalchemy import Column, Integer, String, Date, ForeignKey, CheckConstraint
from sqlalchemy.orm import relationship
from app.database.session import Base


class AcademicYearModel(Base):
    __tablename__ = "academic_year"

    academic_year_id = Column(Integer, primary_key=True, autoincrement=True)
    university_id = Column(Integer, ForeignKey("university.university_id", ondelete="CASCADE"), nullable=False)
    name = Column(String(50), nullable=False)
    start_date = Column(Date, nullable=False)
    end_date = Column(Date, nullable=False)

    university = relationship("UniversityModel", back_populates="academic_years")
    semesters = relationship("SemesterModel", back_populates="academic_year")

    __table_args__ = (
        CheckConstraint("start_date < end_date", name="academic_year_check"),
    )