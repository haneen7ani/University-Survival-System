from sqlalchemy import Column, Integer, String
from sqlalchemy.orm import relationship
from app.database.session import Base


class CharacterModel(Base):
    __tablename__ = "character"

    character_id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(100), nullable=False)
    evolution_level = Column(Integer, nullable=False)
    image_url = Column(String(500), nullable=True)

    students = relationship("StudentCharacterModel", back_populates="character")