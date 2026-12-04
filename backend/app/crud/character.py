from sqlalchemy.orm import Session
from app.models.character import CharacterModel
from app.schemas.character import CharacterCreate, CharacterUpdate
from app.crud.base import CRUDBase


class CRUDCharacter(CRUDBase[CharacterModel, CharacterCreate, CharacterUpdate]):
    def get(self, db: Session, id: int) -> CharacterModel | None:
        return db.query(CharacterModel).filter(CharacterModel.character_id == id).first()

    def get_multi(self, db: Session, *, skip: int = 0, limit: int = 100):
        return db.query(CharacterModel).offset(skip).limit(limit).all()


character = CRUDCharacter(CharacterModel)