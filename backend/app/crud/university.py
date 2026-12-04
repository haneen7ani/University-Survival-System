from sqlalchemy.orm import Session
from app.models.university import UniversityModel
from app.schemas.university import UniversityCreate, UniversityUpdate
from app.crud.base import CRUDBase


class CRUDUniversity(CRUDBase[UniversityModel, UniversityCreate, UniversityUpdate]):
    def get(self, db: Session, id: int) -> UniversityModel | None:
        return db.query(UniversityModel).filter(UniversityModel.university_id == id).first()

    def get_multi(self, db: Session, *, skip: int = 0, limit: int = 100):
        return db.query(UniversityModel).offset(skip).limit(limit).all()


university = CRUDUniversity(UniversityModel)