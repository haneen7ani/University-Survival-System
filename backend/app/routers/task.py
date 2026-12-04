from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List

from app.database import get_db
from app.models.task import TaskModel
from app.schemas.task import TaskCreate, TaskRead, TaskUpdate
from app.crud.task import task

router = APIRouter(prefix="/tasks", tags=["Tasks"])


@router.post("/", response_model=TaskRead, status_code=201)
def create_task(tsk: TaskCreate, db: Session = Depends(get_db)):
    return task.create(db, obj_in=tsk)


@router.get("/", response_model=List[TaskRead])
def list_tasks(skip: int = Query(0, ge=0), limit: int = Query(100, le=1000), db: Session = Depends(get_db)):
    return task.get_multi(db, skip=skip, limit=limit)


@router.get("/{tsk_id}", response_model=TaskRead)
def get_task(tsk_id: int, db: Session = Depends(get_db)):
    db_tsk = task.get(db, tsk_id)
    if not db_tsk:
        raise HTTPException(404, "Task not found")
    return db_tsk


@router.get("/student/{student_id}", response_model=List[TaskRead])
def get_by_student(student_id: int, db: Session = Depends(get_db)):
    return task.get_by_student(db, student_id)


@router.patch("/{tsk_id}", response_model=TaskRead)
def update_task(tsk_id: int, tsk: TaskUpdate, db: Session = Depends(get_db)):
    db_tsk = task.get(db, tsk_id)
    if not db_tsk:
        raise HTTPException(404, "Task not found")
    return task.update(db, db_obj=db_tsk, obj_in=tsk)


@router.delete("/{tsk_id}", status_code=204)
def delete_task(tsk_id: int, db: Session = Depends(get_db)):
    db_tsk = task.get(db, tsk_id)
    if not db_tsk:
        raise HTTPException(404, "Task not found")
    task.remove(db, id=tsk_id)