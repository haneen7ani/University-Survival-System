
from sqlalchemy.orm import Session

from app.models.faq import FaqModel
from app.schemas.faq import FaqCreate, FaqUpdate
from app.crud.base import CRUDBase


class CRUDFaq(
    CRUDBase[FaqModel, FaqCreate, FaqUpdate]
):

    def get(
        self,
        db: Session,
        id: int
    ) -> FaqModel | None:
        return (
            db.query(FaqModel)
            .filter(FaqModel.faq_id == id)
            .first()
        )

    def get_by_category(
        self,
        db: Session,
        faq_category_id: int
    ):
        return (
            db.query(FaqModel)
            .filter(FaqModel.faq_category_id == faq_category_id)
            .all()
        )


faq = CRUDFaq(FaqModel)
