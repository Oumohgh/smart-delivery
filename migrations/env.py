from alembic import context

import app.core.models  # noqa: F401
from app.core.config import settings
from app.core.database import Base, engine

target_metadata = Base.metadata


def migrate(connection=None):
    options = {"target_metadata": target_metadata, "compare_type": True}
    if connection is None:
        options.update(url=settings.DATABASE_URL, literal_binds=True)
    else:
        options["connection"] = connection
    context.configure(**options)
    with context.begin_transaction():
        context.run_migrations()


if context.is_offline_mode():
    migrate()
else:
    with engine.connect() as connection:
        migrate(connection)
