
from fastapi import APIRouter, Depends, HTTPException, Query, Response
from sqlalchemy.orm import Session
from typing import List

from app.database import get_db
from app.core.deps import get_current_user, get_current_admin
from app.models.academic_risk import AcademicRiskModel
from app.schemas.academic_risk import (
    AcademicRiskCreate,
    AcademicRiskRead,
    AcademicRiskUpdate,
)
from app.crud.academic_risk import academic_risk


router = APIRouter(
    prefix="/academic-risks",
    tags=["Academic Risks"],
)


# Get Current Student Academic Risks
# Keep student-specific routes before /{ar_id}.
@router.get(
    "/student/{student_id}/semester/{semester_id}",
    response_model=AcademicRiskRead,
)
def get_my_academic_risk_by_semester(
    student_id: int,
    semester_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    if student_id != current_user.student_id:
        raise HTTPException(
            status_code=403,
            detail="You can only access your own academic risks",
        )

    db_ar = (
        db.query(AcademicRiskModel)
        .filter(
            AcademicRiskModel.student_id == current_user.student_id,
            AcademicRiskModel.semester_id == semester_id,
        )
        .first()
    )

    if not db_ar:
        raise HTTPException(
            status_code=404,
            detail="Academic risk not found",
        )

    return db_ar


@router.get(
    "/student/{student_id}",
    response_model=List[AcademicRiskRead],
)
def get_my_academic_risks(
    student_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    if student_id != current_user.student_id:
        raise HTTPException(
            status_code=403,
            detail="You can only access your own academic risks",
        )

    return academic_risk.get_by_student(
        db,
        current_user.student_id,
    )


# Create Academic Risk (Admin Only)
@router.post("/", response_model=AcademicRiskRead, status_code=201)
def create_academic_risk(
    ar: AcademicRiskCreate,
    db: Session = Depends(get_db),
    admin: bool = Depends(get_current_admin),
):
    return academic_risk.create(db, obj_in=ar)


# List All Academic Risks (Admin Only)
@router.get("/", response_model=List[AcademicRiskRead])
def list_academic_risks(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    db: Session = Depends(get_db),
    admin: bool = Depends(get_current_admin),
):
    return academic_risk.get_multi(
        db,
        skip=skip,
        limit=limit,
    )


# Get Academic Risk by ID (Admin Only)
@router.get("/{ar_id}", response_model=AcademicRiskRead)
def get_academic_risk(
    ar_id: int,
    db: Session = Depends(get_db),
    admin: bool = Depends(get_current_admin),
):
    db_ar = academic_risk.get(db, ar_id)

    if not db_ar:
        raise HTTPException(
            status_code=404,
            detail="Academic risk not found",
        )

    return db_ar


# Update Academic Risk (Admin Only)
@router.patch("/{ar_id}", response_model=AcademicRiskRead)
def update_academic_risk(
    ar_id: int,
    ar: AcademicRiskUpdate,
    db: Session = Depends(get_db),
    admin: bool = Depends(get_current_admin),
):
    db_ar = academic_risk.get(db, ar_id)

    if not db_ar:
        raise HTTPException(
            status_code=404,
            detail="Academic risk not found",
        )

    return academic_risk.update(
        db,
        db_obj=db_ar,
        obj_in=ar,
    )


# Delete Academic Risk (Admin Only)
@router.delete("/{ar_id}", status_code=204)
def delete_academic_risk(
    ar_id: int,
    db: Session = Depends(get_db),
    admin: bool = Depends(get_current_admin),
):
    db_ar = academic_risk.get(db, ar_id)

    if not db_ar:
        raise HTTPException(
            status_code=404,
            detail="Academic risk not found",
        )

    academic_risk.remove(db, id=ar_id)

    return Response(status_code=204)
