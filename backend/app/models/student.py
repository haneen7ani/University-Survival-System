
from sqlalchemy import (
    Column,
    Integer,
    String,
    Numeric,
    ForeignKey,
    CheckConstraint,
    UniqueConstraint
)
from sqlalchemy.orm import relationship
from app.database.session import Base


class StudentModel(Base):
    __tablename__ = "student"

    student_id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(150), nullable=False)
    email = Column(String(255), nullable=False, index=True)
    password_hash = Column(String(255), nullable=False)
    level = Column(Integer, nullable=True)
    gpa = Column(Numeric(4, 2), nullable=True)

    program_id = Column(
        Integer,
        ForeignKey("program.program_id", ondelete="CASCADE"),
        nullable=False
    )

    program = relationship("ProgramModel", back_populates="students")
    enrollments = relationship("EnrollmentModel", back_populates="student")
    study_plans = relationship("StudyPlanModel", back_populates="student")
    tasks = relationship("TaskModel", back_populates="student")
    notifications = relationship("NotificationModel", back_populates="student")

    student_characters = relationship(
        "StudentCharacterModel",
        back_populates="student"
    )

    student_achievements = relationship(
        "StudentAchievementModel",
        back_populates="student"
    )

    academic_risks = relationship("AcademicRiskModel", back_populates="student")

    progress = relationship(
        "StudentProgressModel",
        back_populates="student",
        uselist=False
    )

    __table_args__ = (
        UniqueConstraint("email", name="student_email_key"),
        CheckConstraint(
            "gpa >= 0 AND gpa <= 4",
            name="student_gpa_check"
        ),
    )
