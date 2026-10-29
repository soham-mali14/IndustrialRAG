from contextlib import contextmanager
from typing import Iterator

from sqlalchemy.orm import Session

from database.models import SessionLocal, init_db


@contextmanager
def get_session() -> Iterator[Session]:
    """Provide a database session and close it safely after use."""
    session = SessionLocal()
    try:
        yield session
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()


__all__ = ["get_session", "init_db"]
