from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Text
from sqlalchemy.orm import relationship
from app.database.session import Base


class DeadlineModel(Base):
    __tablename__ = "deadline"

    deadline_id = Column(Integer, primary_key=True, autoincrement=True)
    course_offering_id = Column(Integer, ForeignKey("course_offering.course_offering_id", ondelete="CASCADE"), nullable=False)
    title = Column(String(200), nullable=False)
    due_date = Column(DateTime, nullable=False)
    deadline_type = Column(String(50), nullable=True)

    course_offering = relationship("CourseOfferingModel", back_populates="deadlines")