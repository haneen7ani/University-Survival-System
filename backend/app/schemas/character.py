from pydantic import BaseModel, ConfigDict
from typing import Optional


class CharacterBase(BaseModel):
    name: str
    evolution_level: int
    image_url: Optional[str] = None


class CharacterCreate(CharacterBase):
    pass


class CharacterUpdate(CharacterBase):
    name: Optional[str] = None
    evolution_level: Optional[int] = None
    image_url: Optional[str] = None


class CharacterRead(CharacterBase):
    character_id: int

    model_config = ConfigDict(from_attributes=True)