
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from app.database import get_db
from app.crud.student import student
from app.schemas.student import StudentLogin
from app.core.security import verify_password, create_access_token

router = APIRouter(prefix="/auth", tags=["Auth"])


def authenticate_user(email: str, password: str, db: Session):
    db_stu = student.get_by_email(db, email)

    if not db_stu or not verify_password(password, db_stu.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid credentials"
        )

    return db_stu


# JSON Login - Flutter
@router.post("/login")
def login(
    credentials: StudentLogin,
    db: Session = Depends(get_db)
):
    db_stu = authenticate_user(
        credentials.email,
        credentials.password,
        db
    )

    token = create_access_token({"sub": str(db_stu.student_id)})

    return {
        "access_token": token,
        "token_type": "bearer"
    }


# OAuth2 Login - Swagger
@router.post("/token")
def login_for_swagger(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db)
):
    db_stu = authenticate_user(
        form_data.username,
        form_data.password,
        db
    )

    token = create_access_token({"sub": str(db_stu.student_id)})

    return {
        "access_token": token,
        "token_type": "bearer"
    }
