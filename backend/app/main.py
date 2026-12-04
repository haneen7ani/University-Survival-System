from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

# استيراد كل راوتر بشكل مباشر من ملفه
from app.routers import university
from app.routers import college
from app.routers import program
from app.routers import program_course
from app.routers import course
from app.routers import course_prerequisite
from app.routers import academic_year
from app.routers import semester
from app.routers import course_offering
from app.routers import student
from app.routers import enrollment
from app.routers import grade
from app.routers import deadline
from app.routers import task
from app.routers import study_plan
from app.routers import study_plan_item
from app.routers import academic_risk
from app.routers import achievement
from app.routers import student_achievement
from app.routers import character
from app.routers import student_character
from app.routers import student_progress
from app.routers import notification
from app.routers import faq_category
from app.routers import faq

from app.database import Base, engine

from app.core import auth

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="University Survival API",
    description="API for managing university student life",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# تسجيل الراوترز
app.include_router(university.router)
app.include_router(college.router)
app.include_router(program.router)
app.include_router(program_course.router)
app.include_router(course.router)
app.include_router(course_prerequisite.router)
app.include_router(academic_year.router)
app.include_router(semester.router)
app.include_router(course_offering.router)
app.include_router(student.router)
app.include_router(enrollment.router)
app.include_router(grade.router)
app.include_router(deadline.router)
app.include_router(task.router)
app.include_router(study_plan.router)
app.include_router(study_plan_item.router)
app.include_router(academic_risk.router)
app.include_router(achievement.router)
app.include_router(student_achievement.router)
app.include_router(character.router)
app.include_router(student_character.router)
app.include_router(student_progress.router)
app.include_router(notification.router)
app.include_router(faq_category.router)
app.include_router(faq.router)

app.include_router(auth.router, prefix="/auth", tags=["Auth"])


@app.get("/")
def root():
    return {"message": "University Survival API", "version": "1.0.0"}


@app.get("/health")
def health():
    return {"status": "ok"}