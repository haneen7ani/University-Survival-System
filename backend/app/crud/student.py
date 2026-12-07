
from sqlalchemy.orm import Session

from app.models.student import StudentModel
from app.schemas.student import StudentCreate, StudentUpdate
from app.crud.base import CRUDBase
from app.core.security import hash_password


class CRUDStudent(CRUDBase[StudentModel, StudentCreate, StudentUpdate]):

    def get(
        self,
        db: Session,
        id: int
    ) -> StudentModel | None:
        return (
            db.query(StudentModel)
            .filter(StudentModel.student_id == id)
            .first()
        )

    def get_by_email(
        self,
        db: Session,
        email: str
    ) -> StudentModel | None:
        return (
            db.query(StudentModel)
            .filter(StudentModel.email == email)
            .first()
        )

    def get_by_program(
        self,
        db: Session,
        program_id: int
    ):
        return (
            db.query(StudentModel)
            .filter(StudentModel.program_id == program_id)
            .all()
        )

    def create(
        self,
        db: Session,
        *,
        obj_in: StudentCreate
    ) -> StudentModel:

        obj_data = obj_in.model_dump(exclude={"password"})

        db_obj = StudentModel(
            **obj_data,
            password_hash=hash_password(obj_in.password)
        )

        try:
            db.add(db_obj)
            db.commit()
            db.refresh(db_obj)
            return db_obj

        except Exception:
            db.rollback()
            raise


student = CRUDStudent(StudentModel)
