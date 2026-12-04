from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.crud.student import student
from app.schemas.student import StudentLogin
from app.core.security import verify_password, create_access_token

router = APIRouter(prefix="/auth", tags=["Auth"])

@router.post("/login")
def login(credentials: StudentLogin, db: Session = Depends(get_db)):
    db_stu = student.get_by_email(db, credentials.email)
    if not db_stu or not verify_password(credentials.password, db_stu.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, 
            detail="Invalid credentials"
        )
    
    token = create_access_token({"sub": str(db_stu.student_id)})
    return {"access_token": token, "token_type": "bearer"}