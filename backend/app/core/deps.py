
import secrets

import jwt
from fastapi import Depends, Header, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session

from app.database import get_db
from app.core.config import settings
from app.crud.student import student


oauth2_scheme = OAuth2PasswordBearer(
    tokenUrl="/auth/auth/token"
)


def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db),
):
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )

    try:
        payload = jwt.decode(
            token,
            settings.SECRET_KEY,
            algorithms=[settings.ALGORITHM],
        )

        subject = payload.get("sub")

        if not isinstance(subject, str) or not subject.isdigit():
            raise credentials_exception

        student_id = int(subject)

    except (jwt.InvalidTokenError, TypeError, ValueError):
        raise credentials_exception

    user = student.get(db, student_id)

    if user is None:
        raise credentials_exception

    return user


def get_current_admin(
    x_admin_key: str | None = Header(
        default=None,
        alias="X-Admin-Key",
    ),
):
    if (
        not x_admin_key
        or not secrets.compare_digest(
            x_admin_key,
            settings.ADMIN_API_KEY,
        )
    ):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required",
        )

    return True
