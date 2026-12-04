from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List

from app.database import get_db
from app.models.study_plan_item import StudyPlanItemModel
from app.schemas.study_plan_item import StudyPlanItemCreate, StudyPlanItemRead, StudyPlanItemUpdate
from app.crud.study_plan_item import study_plan_item

router = APIRouter(prefix="/study-plan-items", tags=["Study Plan Items"])


@router.post("/", response_model=StudyPlanItemRead, status_code=201)
def create_study_plan_item(spi: StudyPlanItemCreate, db: Session = Depends(get_db)):
    return study_plan_item.create(db, obj_in=spi)


@router.get("/", response_model=List[StudyPlanItemRead])
def list_study_plan_items(skip: int = Query(0, ge=0), limit: int = Query(100, le=1000), db: Session = Depends(get_db)):
    return study_plan_item.get_multi(db, skip=skip, limit=limit)


@router.get("/{spi_id}", response_model=StudyPlanItemRead)
def get_study_plan_item(spi_id: int, db: Session = Depends(get_db)):
    db_spi = study_plan_item.get(db, spi_id)
    if not db_spi:
        raise HTTPException(404, "Study plan item not found")
    return db_spi


@router.get("/study-plan/{study_plan_id}", response_model=List[StudyPlanItemRead])
def get_by_study_plan(study_plan_id: int, db: Session = Depends(get_db)):
    return study_plan_item.get_by_study_plan(db, study_plan_id)


@router.patch("/{spi_id}", response_model=StudyPlanItemRead)
def update_study_plan_item(spi_id: int, spi: StudyPlanItemUpdate, db: Session = Depends(get_db)):
    db_spi = study_plan_item.get(db, spi_id)
    if not db_spi:
        raise HTTPException(404, "Study plan item not found")
    return study_plan_item.update(db, db_obj=db_spi, obj_in=spi)


@router.delete("/{spi_id}", status_code=204)
def delete_study_plan_item(spi_id: int, db: Session = Depends(get_db)):
    db_spi = study_plan_item.get(db, spi_id)
    if not db_spi:
        raise HTTPException(404, "Study plan item not found")
    study_plan_item.remove(db, id=spi_id)