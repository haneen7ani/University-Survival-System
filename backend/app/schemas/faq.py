from pydantic import BaseModel, ConfigDict
from datetime import datetime
from typing import Optional


class FaqBase(BaseModel):
    faq_category_id: int
    question: str
    answer: str


class FaqCreate(FaqBase):
    pass


class FaqUpdate(FaqBase):
    faq_category_id: Optional[int] = None
    question: Optional[str] = None
    answer: Optional[str] = None


class FaqRead(FaqBase):
    faq_id: int
    last_updated: datetime

    model_config = ConfigDict(from_attributes=True)