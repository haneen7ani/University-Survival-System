from pydantic import BaseModel, ConfigDict,Field
from typing import Optional


class AchievementBase(BaseModel):
    name: str
    description: Optional[str] = None
    xp_reward: int = Field(ge=0)


class AchievementCreate(AchievementBase):
    pass


class AchievementUpdate(AchievementBase):
    name: Optional[str] = None
    description: Optional[str] = None
    xp_reward: Optional[int] = Field(default=None, ge=0)


class AchievementRead(AchievementBase):
    achievement_id: int

    model_config = ConfigDict(from_attributes=True)