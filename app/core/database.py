from sqlalchemy import create_engine, event
from sqlalchemy.engine import make_url
from sqlalchemy.orm import declarative_base, sessionmaker

from app.core.config import settings


def make_engine(url: str):
    sqlite = make_url(url).get_backend_name() == "sqlite"
    db_engine = create_engine(
        url, pool_pre_ping=True, connect_args={"autocommit": False} if sqlite else {}
    )
    if sqlite:
        @event.listens_for(db_engine, "connect")
        def sqlite_foreign_keys(connection, _record):
            autocommit = connection.autocommit
            connection.autocommit = True
            connection.execute("PRAGMA foreign_keys=ON")
            connection.autocommit = autocommit

    return db_engine


engine = make_engine(settings.DATABASE_URL)
SessionLocal = sessionmaker(autoflush=False, bind=engine)
Base = declarative_base()


def get_db():
    with SessionLocal() as db:
        yield db
