from pydantic import BaseModel, ConfigDict
from datetime import datetime
from typing import Optional


class NotificationBase(BaseModel):
    student_id: int
    title: str
    message: Optional[str] = None
    scheduled_at: Optional[datetime] = None
    is_read: bool = False


class NotificationCreate(NotificationBase):
    pass


class NotificationUpdate(NotificationBase):
    student_id: Optional[int] = None
    title: Optional[str] = None
    message: Optional[str] = None
    scheduled_at: Optional[datetime] = None
    is_read: Optional[bool] = None


class NotificationRead(NotificationBase):
    notification_id: int

    model_config = ConfigDict(from_attributes=True)