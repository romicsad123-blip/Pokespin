"""Сессия базы данных: своя на каждый запрос."""
from collections.abc import Generator

from sqlalchemy.orm import Session, sessionmaker

from models import engine  # engine с прошлого урока

SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine,
)


def get_session() -> Generator[Session, None, None]:
    session = SessionLocal()
    try:
        yield session  # отдаём сессию эндпоинту
    finally:
        session.close()  # закрываем, даже если была ошибка
