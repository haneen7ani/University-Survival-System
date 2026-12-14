
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List

from app.database import get_db
from app.models.faq_category import FaqCategoryModel
from app.schemas.faq_category import (
    FaqCategoryCreate,
    FaqCategoryRead,
    FaqCategoryUpdate,
)
from app.crud.faq_category import faq_category
from app.core.deps import get_current_admin

router = APIRouter(prefix="/faq-categories", tags=["FAQ Categories"])


@router.post(
    "/",
    response_model=FaqCategoryRead,
    status_code=201,
    dependencies=[Depends(get_current_admin)],
)
def create_faq_category(fc: FaqCategoryCreate, db: Session = Depends(get_db)):
    return faq_category.create(db, obj_in=fc)


@router.get("/", response_model=List[FaqCategoryRead])
def list_faq_categories(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, le=1000),
    db: Session = Depends(get_db),
):
    return faq_category.get_multi(db, skip=skip, limit=limit)


@router.get("/{fc_id}", response_model=FaqCategoryRead)
def get_faq_category(fc_id: int, db: Session = Depends(get_db)):
    db_fc = faq_category.get(db, fc_id)
    if not db_fc:
        raise HTTPException(404, "FAQ category not found")
    return db_fc


@router.get("/university/{university_id}", response_model=List[FaqCategoryRead])
def get_by_university(university_id: int, db: Session = Depends(get_db)):
    return faq_category.get_by_university(db, university_id)


@router.patch(
    "/{fc_id}",
    response_model=FaqCategoryRead,
    dependencies=[Depends(get_current_admin)],
)
def update_faq_category(fc_id: int, fc: FaqCategoryUpdate, db: Session = Depends(get_db)):
    db_fc = faq_category.get(db, fc_id)
    if not db_fc:
        raise HTTPException(404, "FAQ category not found")
    return faq_category.update(db, db_obj=db_fc, obj_in=fc)


@router.delete(
    "/{fc_id}",
    status_code=204,
    dependencies=[Depends(get_current_admin)],
)
def delete_faq_category(fc_id: int, db: Session = Depends(get_db)):
    db_fc = faq_category.get(db, fc_id)
    if not db_fc:
        raise HTTPException(404, "FAQ category not found")
    faq_category.remove(db, id=fc_id)
