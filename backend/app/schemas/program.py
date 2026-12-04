from pydantic import BaseModel, ConfigDict, Field
from typing import Optional


class ProgramBase(BaseModel):
    name: str
    degree_type: Optional[str] = None
    duration_years: Optional[int] = Field(default=None, gt=0)
    college_id: int


class ProgramCreate(ProgramBase):
    pass


class ProgramUpdate(ProgramBase):
    name: Optional[str] = None
    degree_type: Optional[str] = None
    duration_years: Optional[int] = Field(default=None, gt=0)
    college_id: Optional[int] = None


class ProgramRead(ProgramBase):
    program_id: int

    model_config = ConfigDict(from_attributes=True)