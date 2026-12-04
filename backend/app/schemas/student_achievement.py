from pydantic import BaseModel, ConfigDict
from datetime import datetime


class StudentAchievementRead(BaseModel):
    achievement_id: int
    student_id: int
    unlocked_at: datetime

    model_config = ConfigDict(from_attributes=True)