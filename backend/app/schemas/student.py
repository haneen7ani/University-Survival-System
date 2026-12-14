
from pydantic import BaseModel, ConfigDict, EmailStr, Field
from decimal import Decimal
from typing import Optional


class StudentBase(BaseModel):
    name: str
    email: EmailStr
    level: Optional[int] = None
    gpa: Optional[Decimal] = Field(default=None, ge=0, le=4)
    program_id: int


class StudentCreate(BaseModel):
    name: str
    email: EmailStr
    password: str = Field(..., min_length=8)
    level: Optional[int] = None
    program_id: int


class StudentUpdate(StudentBase):
    name: Optional[str] = None
    email: Optional[EmailStr] = None
    level: Optional[int] = None
    gpa: Optional[Decimal] = Field(default=None, ge=0, le=4)
    program_id: Optional[int] = None
    password: Optional[str] = Field(default=None, min_length=8)


class StudentProfileUpdate(BaseModel):
    name: str = Field(..., min_length=1, max_length=150)


class StudentRead(StudentBase):
    student_id: int

    model_config = ConfigDict(from_attributes=True)


class StudentLogin(BaseModel):
    email: EmailStr
    password: str
