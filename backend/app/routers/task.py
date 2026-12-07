
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session
from typing import List

from app.database import get_db
from app.models.task import TaskModel
from app.schemas.task import TaskCreate, TaskRead, TaskUpdate
from app.core.deps import get_current_user

router = APIRouter(prefix="/tasks", tags=["Tasks"])


@router.post("/", response_model=TaskRead, status_code=status.HTTP_201_CREATED)
def create_task(
    tsk: TaskCreate,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    db_task = TaskModel(
        **tsk.model_dump(),
        student_id=current_user.student_id
    )

    db.add(db_task)
    db.commit()
    db.refresh(db_task)

    return db_task


@router.get("/", response_model=List[TaskRead])
def list_tasks(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    return (
        db.query(TaskModel)
        .filter(TaskModel.student_id == current_user.student_id)
        .order_by(TaskModel.due_date.asc(), TaskModel.task_id.asc())
        .offset(skip)
        .limit(limit)
        .all()
    )


@router.get("/student/{student_id}", response_model=List[TaskRead])
def get_by_student(
    student_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    if student_id != current_user.student_id:
        raise HTTPException(status_code=403, detail="Not allowed")

    return (
        db.query(TaskModel)
        .filter(TaskModel.student_id == current_user.student_id)
        .all()
    )


@router.get("/{tsk_id}", response_model=TaskRead)
def get_task(
    tsk_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    db_task = (
        db.query(TaskModel)
        .filter(
            TaskModel.task_id == tsk_id,
            TaskModel.student_id == current_user.student_id
        )
        .first()
    )

    if not db_task:
        raise HTTPException(status_code=404, detail="Task not found")

    return db_task


@router.patch("/{tsk_id}", response_model=TaskRead)
def update_task(
    tsk_id: int,
    tsk: TaskUpdate,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    db_task = (
        db.query(TaskModel)
        .filter(
            TaskModel.task_id == tsk_id,
            TaskModel.student_id == current_user.student_id
        )
        .first()
    )

    if not db_task:
        raise HTTPException(status_code=404, detail="Task not found")

    update_data = tsk.model_dump(exclude_unset=True)

    for field, value in update_data.items():
        setattr(db_task, field, value)

    db.commit()
    db.refresh(db_task)

    return db_task


@router.delete("/{tsk_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_task(
    tsk_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    db_task = (
        db.query(TaskModel)
        .filter(
            TaskModel.task_id == tsk_id,
            TaskModel.student_id == current_user.student_id
        )
        .first()
    )

    if not db_task:
        raise HTTPException(status_code=404, detail="Task not found")

    db.delete(db_task)
    db.commit()

    return None
