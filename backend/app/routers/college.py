
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional

from app.database import get_db
from app.models.college import CollegeModel
from app.schemas.college import CollegeCreate, CollegeRead, CollegeUpdate
from app.crud.college import college
from app.core.deps import get_current_admin

router = APIRouter(prefix="/colleges", tags=["Colleges"])


@router.post(
    "/",
    response_model=CollegeRead,
    status_code=201,
    dependencies=[Depends(get_current_admin)],
)
def create_college(
    col: CollegeCreate,
    db: Session = Depends(get_db),
):
    return college.create(db, obj_in=col)


@router.get("/", response_model=List[CollegeRead])
def list_colleges(
    university_id: Optional[int] = Query(default=None, ge=1),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, le=1000),
    db: Session = Depends(get_db),
):
    query = db.query(CollegeModel)

    if university_id is not None:
        query = query.filter(
            CollegeModel.university_id == university_id
        )

    return (
        query
        .order_by(CollegeModel.college_id)
        .offset(skip)
        .limit(limit)
        .all()
    )


@router.get("/{col_id}", response_model=CollegeRead)
def get_college(
    col_id: int,
    db: Session = Depends(get_db),
):
    db_col = college.get(db, col_id)

    if not db_col:
        raise HTTPException(404, "College not found")

    return db_col


@router.patch(
    "/{col_id}",
    response_model=CollegeRead,
    dependencies=[Depends(get_current_admin)],
)
def update_college(
    col_id: int,
    col: CollegeUpdate,
    db: Session = Depends(get_db),
):
    db_col = college.get(db, col_id)

    if not db_col:
        raise HTTPException(404, "College not found")

    return college.update(db, db_obj=db_col, obj_in=col)


@router.delete(
    "/{col_id}",
    status_code=204,
    dependencies=[Depends(get_current_admin)],
)
def delete_college(
    col_id: int,
    db: Session = Depends(get_db),
):
    db_col = college.get(db, col_id)

    if not db_col:
        raise HTTPException(404, "College not found")

    college.remove(db, id=col_id)
