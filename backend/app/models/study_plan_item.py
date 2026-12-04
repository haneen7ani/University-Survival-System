from sqlalchemy import Column, Integer, Numeric, ForeignKey, CheckConstraint,String
from sqlalchemy.orm import relationship
from app.database.session import Base


class StudyPlanItemModel(Base):
    __tablename__ = "study_plan_item"

    plan_item_id = Column(Integer, primary_key=True, autoincrement=True)
    study_plan_id = Column(Integer, ForeignKey("study_plan.study_plan_id", ondelete="CASCADE"), nullable=False)
    course_id = Column(Integer, ForeignKey("course.course_id", ondelete="CASCADE"), nullable=False)
    planned_hours = Column(Numeric(5, 2), nullable=True)
    status = Column(String(30), nullable=True)

    study_plan = relationship("StudyPlanModel", back_populates="items")
    course = relationship("CourseModel", back_populates="study_plan_items")

    __table_args__ = (
        CheckConstraint("planned_hours >= 0", name="study_plan_item_planned_hours_check"),
    )