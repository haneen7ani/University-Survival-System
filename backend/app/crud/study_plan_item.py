
from sqlalchemy.orm import Session

from app.models.study_plan_item import StudyPlanItemModel
from app.schemas.study_plan_item import StudyPlanItemCreate, StudyPlanItemUpdate
from app.crud.base import CRUDBase


class CRUDStudyPlanItem(
    CRUDBase[StudyPlanItemModel, StudyPlanItemCreate, StudyPlanItemUpdate]
):

    def get(
        self,
        db: Session,
        id: int
    ) -> StudyPlanItemModel | None:
        return (
            db.query(StudyPlanItemModel)
            .filter(StudyPlanItemModel.plan_item_id == id)
            .first()
        )

    def get_by_study_plan(
        self,
        db: Session,
        study_plan_id: int
    ):
        return (
            db.query(StudyPlanItemModel)
            .filter(StudyPlanItemModel.study_plan_id == study_plan_id)
            .all()
        )


study_plan_item = CRUDStudyPlanItem(StudyPlanItemModel)
