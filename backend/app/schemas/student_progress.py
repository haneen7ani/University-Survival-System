from pydantic import BaseModel, ConfigDict, Field
from typing import Optional


class StudentProgressRead(BaseModel):
    student_id: int
    total_xp: int
    level: int
    current_streak: int

    model_config = ConfigDict(from_attributes=True)


class StudentProgressUpdate(BaseModel):
    total_xp: Optional[int] = Field(default=None, ge=0)
    level: Optional[int] = Field(default=None, ge=1)
    current_streak: Optional[int] = Field(default=None, ge=0)