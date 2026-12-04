from sqlalchemy import Column, Integer, String, ForeignKey
from sqlalchemy.orm import relationship
from app.database.session import Base


class CollegeModel(Base):
    __tablename__ = "college"

    college_id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(150), nullable=False)
    university_id = Column(Integer, ForeignKey("university.university_id", ondelete="CASCADE"), nullable=False)

    university = relationship("UniversityModel", back_populates="colleges")
    programs = relationship("ProgramModel", back_populates="college")