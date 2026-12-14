
from pydantic import BaseModel, ConfigDict, Field
from typing import Optional


class StudentCharacterRead(BaseModel):
    character_id: int
    student_id: int
    current_stage: int

    model_config = ConfigDict(from_attributes=True)


class StudentCharacterUpdate(BaseModel):
    current_stage: Optional[int] = Field(default=None, ge=1)
