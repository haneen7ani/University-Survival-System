from sqlalchemy.orm import Session
from app.models.student import StudentModel
from app.schemas.student import StudentCreate, StudentUpdate
from app.crud.base import CRUDBase


class CRUDStudent(CRUDBase[StudentModel, StudentCreate, StudentUpdate]):
    def get(self, db: Session, id: int) -> StudentModel | None:
        return db.query(StudentModel).filter(StudentModel.student_id == id).first()

    def get_by_email(self, db: Session, email: str) -> StudentModel | None:
        return db.query(StudentModel).filter(StudentModel.email == email).first()

    def get_multi(self, db: Session, *, skip: int = 0, limit: int = 100):
        return db.query(StudentModel).offset(skip).limit(limit).all()

    def get_by_program(self, db: Session, program_id: int):
        return db.query(StudentModel).filter(StudentModel.program_id == program_id).all()


student = CRUDStudent(StudentModel)