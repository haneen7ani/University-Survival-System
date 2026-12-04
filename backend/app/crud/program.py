from sqlalchemy.orm import Session
from app.models.program import ProgramModel
from app.schemas.program import ProgramCreate, ProgramUpdate
from app.crud.base import CRUDBase


class CRUDProgram(CRUDBase[ProgramModel, ProgramCreate, ProgramUpdate]):
    def get(self, db: Session, id: int) -> ProgramModel | None:
        return db.query(ProgramModel).filter(ProgramModel.program_id == id).first()

    def get_multi(self, db: Session, *, skip: int = 0, limit: int = 100):
        return db.query(ProgramModel).offset(skip).limit(limit).all()


program = CRUDProgram(ProgramModel)