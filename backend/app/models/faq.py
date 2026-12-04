from sqlalchemy import Column, Integer, Text, ForeignKey, DateTime
from sqlalchemy.orm import relationship
from datetime import datetime
from app.database.session import Base


class FaqModel(Base):
    __tablename__ = "faq"

    faq_id = Column(Integer, primary_key=True, autoincrement=True)
    faq_category_id = Column(Integer, ForeignKey("faq_category.faq_category_id", ondelete="CASCADE"), nullable=False)
    question = Column(Text, nullable=False)
    answer = Column(Text, nullable=False)
    last_updated = Column(DateTime, default=datetime.utcnow, nullable=False)

    category = relationship("FaqCategoryModel", back_populates="faqs")