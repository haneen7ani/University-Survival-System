
from pydantic import BaseModel, ConfigDict, Field
from datetime import datetime
from typing import Optional


class NotificationBase(BaseModel):
    student_id: int = Field(gt=0)
    title: str = Field(min_length=1, max_length=200)
    message: Optional[str] = None
    scheduled_at: Optional[datetime] = None
    is_read: bool = False


class NotificationCreate(NotificationBase):
    pass


class NotificationUpdate(BaseModel):
    title: Optional[str] = Field(default=None, min_length=1, max_length=200)
    message: Optional[str] = None
    scheduled_at: Optional[datetime] = None
    is_read: Optional[bool] = None


class NotificationRead(NotificationBase):
    notification_id: int

    model_config = ConfigDict(from_attributes=True)
