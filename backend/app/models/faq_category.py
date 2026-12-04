from sqlalchemy import Column, Integer, String, ForeignKey
from sqlalchemy.orm import relationship
from app.database.session import Base


class FaqCategoryModel(Base):
    __tablename__ = "faq_category"

    faq_category_id = Column(Integer, primary_key=True, autoincrement=True)
    university_id = Column(Integer, ForeignKey("university.university_id", ondelete="CASCADE"), nullable=False)
    name = Column(String(100), nullable=False)

    university = relationship("UniversityModel", back_populates="faq_categories")
    faqs = relationship("FaqModel", back_populates="category")