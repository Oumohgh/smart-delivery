import os
from pathlib import Path
from uuid import uuid4

import pytest
from sqlalchemy import create_engine, make_url, text


@pytest.fixture(scope="session")
def database():
    test_url = os.environ.get("SDMS_TEST_DATABASE_URL")
    if not test_url:
        pytest.skip("Définir SDMS_TEST_DATABASE_URL avec un PostgreSQL de test dédié")
    url = make_url(test_url)
    if url.get_backend_name() != "postgresql":
        pytest.fail("Les tests d'intégration exigent PostgreSQL")

    schema = f"sdms_test_{uuid4().hex}"
    admin = create_engine(url)
    with admin.begin() as connection:
        connection.execute(text(f'CREATE SCHEMA "{schema}"'))
    scoped_url = url.update_query_dict({"options": f"-csearch_path={schema}"})
    try:
        with pytest.MonkeyPatch.context() as env:
            env.setenv("DATABASE_URL", scoped_url.render_as_string(hide_password=False))
            env.setenv("DEBUG", "false")

            from alembic import command
            from alembic.config import Config
            from app.core.database import engine

            config = Config(str(Path(__file__).resolve().parents[1] / "alembic.ini"))
            command.upgrade(config, "head")
            command.downgrade(config, "4eb48d7dd6df")
            command.upgrade(config, "head")
            command.check(config)
            yield engine
            engine.dispose()
    finally:
        with admin.begin() as connection:
            connection.execute(text(f'DROP SCHEMA "{schema}" CASCADE'))
        admin.dispose()


@pytest.fixture
def api(database, tmp_path, monkeypatch):
    from fastapi.testclient import TestClient
    from app.core.config import settings
    from app.main import app

    with database.begin() as connection:
        connection.execute(text("TRUNCATE zones, clients, destinataires RESTART IDENTITY CASCADE"))
    monkeypatch.setattr(settings, "UPLOAD_DIR", tmp_path)
    with TestClient(app, raise_server_exceptions=False) as client:
        yield client
