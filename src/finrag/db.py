from sqlalchemy import Engine, create_engine

from finrag.config import Settings


def get_engine() -> Engine:
    """Return a SQLAlchemy engine for the database in the settings."""
    return create_engine(Settings().database_url)
