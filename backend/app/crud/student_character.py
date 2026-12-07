
from sqlalchemy.orm import Session
from pydantic import BaseModel

from app.models.student_character import StudentCharacterModel
from app.schemas.student_character import StudentCharacterUpdate
from app.crud.base import CRUDBase


class StudentCharacterCreate(BaseModel):
    character_id: int
    student_id: int
    current_stage: int = 1


class CRUDStudentCharacter(
    CRUDBase[
        StudentCharacterModel,
        StudentCharacterCreate,
        StudentCharacterUpdate
    ]
):

    def get(
        self,
        db: Session,
        id: tuple
    ) -> StudentCharacterModel | None:
        character_id, student_id = id

        return (
            db.query(StudentCharacterModel)
            .filter(
                StudentCharacterModel.character_id == character_id,
                StudentCharacterModel.student_id == student_id
            )
            .first()
        )

    def get_by_student(
        self,
        db: Session,
        student_id: int
    ):
        return (
            db.query(StudentCharacterModel)
            .filter(StudentCharacterModel.student_id == student_id)
            .first()
        )


student_character = CRUDStudentCharacter(StudentCharacterModel)
