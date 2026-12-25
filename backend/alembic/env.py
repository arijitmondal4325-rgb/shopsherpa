import os
from logging.config import fileConfig

from sqlalchemy import engine_from_config
from sqlalchemy import pool

from alembic import context

# this is the Alembic Config object, which provides
# access to the values within the .ini file in use.
config = context.config

# Interpret the config file for Python logging.
# Disabled for Python 3.14 compatibility - logging configured separately if needed.
# if config.config_file_name is not None:
#     fileConfig(config.config_file_name)

# add model's MetaData object here for 'autogenerate support'
# 'target_metadata' is the SQLAlchemy MetaData object for which migrations will be generated.
# import all models here before the target_metadata = Base.metadata line
# The alemc.ini has prepend_sys_path = . so the "app" package should be importable
from app.models.base import Base

# Import all model modules so that their tables are registered in Base.metadata
# This must be done here (in env.py) because Alembic's autogenerate needs to
# see all table definitions when comparing "before" and "after" states.
import app.models.base  # Creates Base = declarative_base()
import app.models.organization  # Registers "organization" table
import app.models.user  # Registers "app_user" table
import app.models.product  # Registers "product" table
import app.models.variant  # Registers "variant" table
import app.models.offer  # Registers "offer" table
import app.models.quote  # Registers "quote" table
import app.models.order  # Registers "order" table
import app.models.stock_reservation  # Registers "stock_reservation" table
import app.models.feed  # Registers "feed" table
import app.models.feed_run  # Registers "feed_run" table
import app.models.feed_row_error  # Registers "feed_row_error" table

target_metadata = Base.metadata


def run_migrations_offline():
    """Run migrations in 'offline' mode.

    This is used to generate scripts without connecting to the database.
    """
    url = config.get_main_option("sqlalchemy.url")
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_bind=True,
        dialect_opts={"paramstyle": "named"},
    )

    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online():
    """Run migrations in 'online' mode.

    This is used to run migrations against a live database connection.
    """
    connectable = engine_from_config(
        config.get_section(config.config_ini_section),
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )

    with connectable.connect() as connection:
        context.configure(
            connection=connection, target_metadata=target_metadata
        )

        with context.begin_transaction():
            context.run_migrations()