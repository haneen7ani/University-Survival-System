from pydantic import BaseModel, ConfigDict
from typing import Optional


class StudentProgressRead(BaseModel):
    student_id: int
    total_xp: int
    level: int
    current_streak: int

    model_config = ConfigDict(from_attributes=True)


class StudentProgressUpdate(BaseModel):
    total_xp: Optional[int] = None
    level: Optional[int] = None
    current_streak: Optional[int] = None