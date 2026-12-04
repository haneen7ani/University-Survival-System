from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List

from app.database import get_db
from app.models.character import CharacterModel
from app.schemas.character import CharacterCreate, CharacterRead, CharacterUpdate
from app.crud.character import character

router = APIRouter(prefix="/characters", tags=["Characters"])


@router.post("/", response_model=CharacterRead, status_code=201)
def create_character(chr: CharacterCreate, db: Session = Depends(get_db)):
    return character.create(db, obj_in=chr)


@router.get("/", response_model=List[CharacterRead])
def list_characters(skip: int = Query(0, ge=0), limit: int = Query(100, le=1000), db: Session = Depends(get_db)):
    return character.get_multi(db, skip=skip, limit=limit)


@router.get("/{chr_id}", response_model=CharacterRead)
def get_character(chr_id: int, db: Session = Depends(get_db)):
    db_chr = character.get(db, chr_id)
    if not db_chr:
        raise HTTPException(404, "Character not found")
    return db_chr


@router.patch("/{chr_id}", response_model=CharacterRead)
def update_character(chr_id: int, chr: CharacterUpdate, db: Session = Depends(get_db)):
    db_chr = character.get(db, chr_id)
    if not db_chr:
        raise HTTPException(404, "Character not found")
    return character.update(db, db_obj=db_chr, obj_in=chr)


@router.delete("/{chr_id}", status_code=204)
def delete_character(chr_id: int, db: Session = Depends(get_db)):
    db_chr = character.get(db, chr_id)
    if not db_chr:
        raise HTTPException(404, "Character not found")
    character.remove(db, id=chr_id)