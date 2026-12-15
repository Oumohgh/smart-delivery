from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, DeclarativeBase

from .config import settings


def get_engine(url: str):
    return create_engine(
        url,echo=settings.DEBUG,
        pool_pre_ping=True)


engine = get_engine(settings.DATABASE_URL)

SessionLocal = sessionmaker(bind=engine,autoflush=False)


class Base(DeclarativeBase):
    pass


def get_db():
    db = SessionLocal()

    try:
        yield db
    finally:
        db.close()