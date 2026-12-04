from pydantic import BaseModel, ConfigDict
from typing import Optional


class UniversityBase(BaseModel):
    name: str
    country: Optional[str] = None
    location: Optional[str] = None


class UniversityCreate(UniversityBase):
    pass


class UniversityUpdate(UniversityBase):
    name: Optional[str] = None


class UniversityRead(UniversityBase):
    university_id: int

    model_config = ConfigDict(from_attributes=True)