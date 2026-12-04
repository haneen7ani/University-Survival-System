from pydantic import BaseModel, ConfigDict
from typing import Optional


class FaqCategoryBase(BaseModel):
    university_id: int
    name: str


class FaqCategoryCreate(FaqCategoryBase):
    pass


class FaqCategoryUpdate(FaqCategoryBase):
    university_id: Optional[int] = None
    name: Optional[str] = None


class FaqCategoryRead(FaqCategoryBase):
    faq_category_id: int

    model_config = ConfigDict(from_attributes=True)