from sqlalchemy.orm import Session
from app.models.faq_category import FaqCategoryModel
from app.schemas.faq_category import FaqCategoryCreate, FaqCategoryUpdate
from app.crud.base import CRUDBase


class CRUDFaqCategory(CRUDBase[FaqCategoryModel, FaqCategoryCreate, FaqCategoryUpdate]):
    def get(self, db: Session, id: int) -> FaqCategoryModel | None:
        return db.query(FaqCategoryModel).filter(FaqCategoryModel.faq_category_id == id).first()

    def get_multi(self, db: Session, *, skip: int = 0, limit: int = 100):
        return db.query(FaqCategoryModel).offset(skip).limit(limit).all()

    def get_by_university(self, db: Session, university_id: int):
        return db.query(FaqCategoryModel).filter(FaqCategoryModel.university_id == university_id).all()


faq_category = CRUDFaqCategory(FaqCategoryModel)