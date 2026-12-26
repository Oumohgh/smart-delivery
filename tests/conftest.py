import os
import secrets

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

# Never import application settings against a deployment URL in this process.
os.environ["DATABASE_URL"] = "sqlite://"
os.environ["JWT_SECRET_KEY"] = secrets.token_hex(32)
os.environ["GROQ_API_KEY"] = ""
os.environ["PUBLIC_TRACKING_ENABLED"] = "true"

from app.core.database import Base, get_db, make_engine  # noqa: E402
from app.main import app  # noqa: E402


@pytest.fixture(scope="session")
def test_engine(tmp_path_factory):
    path = tmp_path_factory.mktemp("smartlogi") / "test.db"
    engine = make_engine(f"sqlite:///{path.as_posix()}")
    Base.metadata.create_all(bind=engine)
    try:
        yield engine
    finally:
        engine.dispose()


@pytest.fixture(scope="function")
def db_session(test_engine):
    with test_engine.connect() as connection:
        transaction = connection.begin()
        try:
            with Session(
                bind=connection, autoflush=False, expire_on_commit=False,
                join_transaction_mode="create_savepoint",
            ) as session:
                yield session
        finally:
            transaction.rollback()


@pytest.fixture(scope="function")
def client(db_session):
    def override_get_db():
        yield db_session

    app.dependency_overrides[get_db] = override_get_db
    try:
        with TestClient(app) as test_client:
            yield test_client
    finally:
        app.dependency_overrides.pop(get_db, None)
