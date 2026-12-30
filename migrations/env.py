from logging.config import fileConfig

from alembic import context

import app.models.users  # noqa: F401  (registers the tables on Base.metadata)
from app.config import Config
from app.db import Base, make_engine

if context.config.config_file_name is not None:
    fileConfig(context.config.config_file_name, disable_existing_loggers=False)

# A URL passed in by code (the test suite) wins over the environment.
database_url = context.config.get_main_option("sqlalchemy.url") or Config().database_url
if not database_url:
    raise SystemExit("Set USERS_API_DATABASE_URL to run migrations.")

with make_engine(database_url).connect() as connection:
    context.configure(connection=connection, target_metadata=Base.metadata)
    with context.begin_transaction():
        context.run_migrations()
