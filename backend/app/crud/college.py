from sqlalchemy.orm import Session
from app.models.college import CollegeModel
from app.schemas.college import CollegeCreate, CollegeUpdate
from app.crud.base import CRUDBase


class CRUDCollege(CRUDBase[CollegeModel, CollegeCreate, CollegeUpdate]):
    def get(self, db: Session, id: int) -> CollegeModel | None:
        return db.query(CollegeModel).filter(CollegeModel.college_id == id).first()

    def get_multi(self, db: Session, *, skip: int = 0, limit: int = 100):
        return db.query(CollegeModel).offset(skip).limit(limit).all()


college = CRUDCollege(CollegeModel)