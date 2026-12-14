
from sqlalchemy import Column, Integer, ForeignKey, DateTime
from sqlalchemy.orm import relationship
from datetime import datetime
from app.database.session import Base


class StudentAchievementModel(Base):
    __tablename__ = "student_achievement"

    achievement_id = Column(
        Integer,
        ForeignKey("achievement.achievement_id", ondelete="CASCADE"),
        primary_key=True,
    )

    student_id = Column(
        Integer,
        ForeignKey("student.student_id", ondelete="CASCADE"),
        primary_key=True,
    )

    unlocked_at = Column(
        DateTime,
        default=datetime.utcnow,
        nullable=False,
    )

    achievement = relationship(
        "AchievementModel",
        back_populates="students",
    )

    student = relationship(
        "StudentModel",
        back_populates="student_achievements",
    )
