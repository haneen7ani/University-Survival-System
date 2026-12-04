from sqlalchemy import Column, Integer, String, Text, CheckConstraint
from sqlalchemy.orm import relationship
from app.database.session import Base


class AchievementModel(Base):
    __tablename__ = "achievement"

    achievement_id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(100), nullable=False)
    description = Column(Text, nullable=True)
    xp_reward = Column(Integer, nullable=False)

    students = relationship("StudentAchievementModel", back_populates="achievement")

    __table_args__ = (
        CheckConstraint("xp_reward >= 0", name="achievement_xp_reward_check"),
    )