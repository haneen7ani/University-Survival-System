
from fastapi import APIRouter, Depends, HTTPException, Query, Response
from sqlalchemy.orm import Session
from typing import List

from app.database import get_db
from app.core.deps import get_current_user, get_current_admin
from app.schemas.character import (
    CharacterCreate,
    CharacterRead,
    CharacterUpdate,
)
from app.crud.character import character


router = APIRouter(
    prefix="/characters",
    tags=["Characters"],
)


# List Characters (Authenticated Students)
@router.get("/", response_model=List[CharacterRead])
def list_characters(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    return character.get_multi(
        db,
        skip=skip,
        limit=limit,
    )


# Get Character by ID (Authenticated Students)
@router.get("/{chr_id}", response_model=CharacterRead)
def get_character(
    chr_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    db_chr = character.get(db, chr_id)

    if not db_chr:
        raise HTTPException(
            status_code=404,
            detail="Character not found",
        )

    return db_chr


# Create Character (Admin Only)
@router.post("/", response_model=CharacterRead, status_code=201)
def create_character(
    chr: CharacterCreate,
    db: Session = Depends(get_db),
    admin: bool = Depends(get_current_admin),
):
    return character.create(db, obj_in=chr)


# Update Character (Admin Only)
@router.patch("/{chr_id}", response_model=CharacterRead)
def update_character(
    chr_id: int,
    chr: CharacterUpdate,
    db: Session = Depends(get_db),
    admin: bool = Depends(get_current_admin),
):
    db_chr = character.get(db, chr_id)

    if not db_chr:
        raise HTTPException(
            status_code=404,
            detail="Character not found",
        )

    return character.update(
        db,
        db_obj=db_chr,
        obj_in=chr,
    )


# Delete Character (Admin Only)
@router.delete("/{chr_id}", status_code=204)
def delete_character(
    chr_id: int,
    db: Session = Depends(get_db),
    admin: bool = Depends(get_current_admin),
):
    db_chr = character.get(db, chr_id)

    if not db_chr:
        raise HTTPException(
            status_code=404,
            detail="Character not found",
        )

    character.remove(db, id=chr_id)

    return Response(status_code=204)
