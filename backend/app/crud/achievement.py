from sqlalchemy.orm import Session
from app.models.achievement import AchievementModel
from app.schemas.achievement import AchievementCreate, AchievementUpdate
from app.crud.base import CRUDBase


class CRUDAchievement(CRUDBase[AchievementModel, AchievementCreate, AchievementUpdate]):
    def get(self, db: Session, id: int) -> AchievementModel | None:
        return db.query(AchievementModel).filter(AchievementModel.achievement_id == id).first()

    def get_multi(self, db: Session, *, skip: int = 0, limit: int = 100):
        return db.query(AchievementModel).offset(skip).limit(limit).all()


achievement = CRUDAchievement(AchievementModel)