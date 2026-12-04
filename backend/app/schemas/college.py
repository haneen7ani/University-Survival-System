from pydantic import BaseModel, ConfigDict
from typing import Optional


class CollegeBase(BaseModel):
    name: str
    university_id: int


class CollegeCreate(CollegeBase):
    pass


class CollegeUpdate(CollegeBase):
    name: Optional[str] = None
    university_id: Optional[int] = None


class CollegeRead(CollegeBase):
    college_id: int

    model_config = ConfigDict(from_attributes=True)