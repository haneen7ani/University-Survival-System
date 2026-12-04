from sqlalchemy import Column, Integer, ForeignKey, UniqueConstraint
from sqlalchemy.orm import relationship
from app.database.session import Base


class StudentCharacterModel(Base):
    __tablename__ = "student_character"

    character_id = Column(Integer, ForeignKey("character.character_id", ondelete="CASCADE"), primary_key=True)
    student_id = Column(Integer, ForeignKey("student.student_id", ondelete="CASCADE"), primary_key=True)
    current_stage = Column(Integer, default=1, nullable=False)

    character = relationship("CharacterModel", back_populates="students")
    student = relationship("StudentModel", back_populates="student_characters")

    __table_args__ = (
        UniqueConstraint("character_id", "student_id", name="student_character_pkey"),
    )