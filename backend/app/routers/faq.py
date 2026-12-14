
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List

from app.database import get_db
from app.models.faq import FaqModel
from app.schemas.faq import FaqCreate, FaqRead, FaqUpdate
from app.crud.faq import faq
from app.core.deps import get_current_admin

router = APIRouter(prefix="/faqs", tags=["FAQs"])


@router.post(
    "/",
    response_model=FaqRead,
    status_code=201,
    dependencies=[Depends(get_current_admin)],
)
def create_faq(fq: FaqCreate, db: Session = Depends(get_db)):
    return faq.create(db, obj_in=fq)


@router.get("/", response_model=List[FaqRead])
def list_faqs(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, le=1000),
    db: Session = Depends(get_db),
):
    return faq.get_multi(db, skip=skip, limit=limit)


@router.get("/{fq_id}", response_model=FaqRead)
def get_faq(fq_id: int, db: Session = Depends(get_db)):
    db_fq = faq.get(db, fq_id)
    if not db_fq:
        raise HTTPException(404, "FAQ not found")
    return db_fq


@router.get("/category/{category_id}", response_model=List[FaqRead])
def get_by_category(category_id: int, db: Session = Depends(get_db)):
    return faq.get_by_category(db, category_id)


@router.patch(
    "/{fq_id}",
    response_model=FaqRead,
    dependencies=[Depends(get_current_admin)],
)
def update_faq(fq_id: int, fq: FaqUpdate, db: Session = Depends(get_db)):
    db_fq = faq.get(db, fq_id)
    if not db_fq:
        raise HTTPException(404, "FAQ not found")
    return faq.update(db, db_obj=db_fq, obj_in=fq)


@router.delete(
    "/{fq_id}",
    status_code=204,
    dependencies=[Depends(get_current_admin)],
)
def delete_faq(fq_id: int, db: Session = Depends(get_db)):
    db_fq = faq.get(db, fq_id)
    if not db_fq:
        raise HTTPException(404, "FAQ not found")
    faq.remove(db, id=fq_id)
