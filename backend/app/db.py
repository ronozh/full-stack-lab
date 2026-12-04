"""Database plumbing: the Engine (connection pool), Session factory and the FastAPI dependency.

- Engine: knows HOW to connect; keeps a pool of open connections.
- Session: a unit of work. We open one per HTTP request and close it afterwards.
"""

from collections.abc import Iterator

from sqlalchemy import MetaData, create_engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from app.config import get_settings

# A naming convention gives every index/constraint a predictable name. Alembic needs
# names to be able to drop or alter constraints in later migrations.
NAMING_CONVENTION = {
    "ix": "ix_%(table_name)s_%(column_0_N_name)s",
    "uq": "uq_%(table_name)s_%(column_0_name)s",
    "ck": "ck_%(table_name)s_%(constraint_name)s",
    "fk": "fk_%(table_name)s_%(column_0_name)s_%(referred_table_name)s",
    "pk": "pk_%(table_name)s",
}


class Base(DeclarativeBase):
    """Every ORM model inherits from Base; Base.metadata collects all their tables."""

    metadata = MetaData(naming_convention=NAMING_CONVENTION)


engine = create_engine(get_settings().database_url, pool_pre_ping=True)
SessionLocal = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)


def get_db() -> Iterator[Session]:
    """FastAPI dependency: yields a Session for one request, then always closes it.

    Tests replace this function via `app.dependency_overrides[get_db]` to use the test DB.
    """
    with SessionLocal() as session:
        yield session
