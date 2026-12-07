
from typing import Generic, TypeVar, Type, Optional, List, Any

from sqlalchemy.orm import Session
from pydantic import BaseModel


ModelType = TypeVar("ModelType")
CreateSchemaType = TypeVar("CreateSchemaType", bound=BaseModel)
UpdateSchemaType = TypeVar("UpdateSchemaType", bound=BaseModel)


class CRUDBase(Generic[ModelType, CreateSchemaType, UpdateSchemaType]):

    def __init__(self, model: Type[ModelType]):
        self.model = model

    def get(self, db: Session, id: Any) -> Optional[ModelType]:
        primary_key = self.model.__mapper__.primary_key

        if len(primary_key) != 1:
            raise NotImplementedError(
                "Composite primary keys require a custom get method."
            )

        return (
            db.query(self.model)
            .filter(primary_key[0] == id)
            .first()
        )

    def get_multi(
        self,
        db: Session,
        *,
        skip: int = 0,
        limit: int = 100
    ) -> List[ModelType]:

        primary_keys = self.model.__mapper__.primary_key

        return (
            db.query(self.model)
            .order_by(*primary_keys)
            .offset(skip)
            .limit(limit)
            .all()
        )

    def create(
        self,
        db: Session,
        *,
        obj_in: CreateSchemaType
    ) -> ModelType:

        obj_data = obj_in.model_dump()
        db_obj = self.model(**obj_data)

        try:
            db.add(db_obj)
            db.commit()
            db.refresh(db_obj)
            return db_obj

        except Exception:
            db.rollback()
            raise

    def update(
        self,
        db: Session,
        *,
        db_obj: ModelType,
        obj_in: UpdateSchemaType
    ) -> ModelType:

        obj_data = obj_in.model_dump(exclude_unset=True)

        try:
            for field, value in obj_data.items():
                setattr(db_obj, field, value)

            db.commit()
            db.refresh(db_obj)
            return db_obj

        except Exception:
            db.rollback()
            raise

    def remove(
        self,
        db: Session,
        *,
        id: Any
    ) -> Optional[ModelType]:

        obj = self.get(db, id)

        if obj is not None:
            try:
                db.delete(obj)
                db.commit()

            except Exception:
                db.rollback()
                raise

        return obj
