from sqlalchemy import Column, Integer, String, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from app.database.session import Base


class TaskModel(Base):
    __tablename__ = "task"

    task_id = Column(Integer, primary_key=True, autoincrement=True)
    student_id = Column(Integer, ForeignKey("student.student_id", ondelete="CASCADE"), nullable=False)
    title = Column(String(200), nullable=False)
    status = Column(String(30), nullable=True)
    priority = Column(String(20), nullable=True)
    due_date = Column(DateTime, nullable=True)

    student = relationship("StudentModel", back_populates="tasks")