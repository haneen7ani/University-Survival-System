
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Boolean
from sqlalchemy.orm import relationship

from app.database.session import Base


class TaskModel(Base):
    __tablename__ = "task"

    task_id = Column(Integer, primary_key=True, autoincrement=True)

    student_id = Column(
        Integer,
        ForeignKey("student.student_id", ondelete="CASCADE"),
        nullable=False
    )

    title = Column(String(200), nullable=False)
    course_name = Column(String(200), nullable=True)
    task_type = Column(String(30), nullable=True)

    status = Column(String(30), nullable=True)
    priority = Column(String(20), nullable=True)
    due_date = Column(DateTime, nullable=True)

    is_completed = Column(Boolean, nullable=False, default=False)

    student = relationship("StudentModel", back_populates="tasks")
