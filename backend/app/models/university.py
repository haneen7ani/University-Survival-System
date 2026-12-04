from sqlalchemy import Column, Integer, String
from sqlalchemy.orm import relationship
from app.database.session import Base


class UniversityModel(Base):
    __tablename__ = "university"

    university_id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(150), nullable=False)
    country = Column(String(100))
    location = Column(String(255))

    colleges = relationship("CollegeModel", back_populates="university")
    academic_years = relationship("AcademicYearModel", back_populates="university")
    faq_categories = relationship("FaqCategoryModel", back_populates="university")