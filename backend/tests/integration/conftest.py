"""Shared fixtures for integration tests (pytest discovers conftest.py automatically).

Session-scoped fixtures run ONCE per test run: we rebuild the test database schema with
Alembic (the same migrations production would use) and load the small seed.
"""

import pytest
from alembic.config import Config
from sqlalchemy import Engine, create_engine, text

from alembic import command
from app.config import get_settings
from app.seed import SCALES, seed


def alembic_config(url: str) -> Config:
    cfg = Config("alembic.ini")
    cfg.set_main_option("sqlalchemy.url", url.replace("%", "%%"))  # ini files treat % specially
    return cfg


@pytest.fixture(scope="session")
def engine() -> Engine:
    url = get_settings().test_database_url
    engine = create_engine(url)
    with engine.begin() as conn:  # start from a completely empty schema
        conn.execute(text("DROP SCHEMA public CASCADE"))
        conn.execute(text("CREATE SCHEMA public"))
    command.upgrade(alembic_config(url), "head")
    yield engine
    engine.dispose()


@pytest.fixture(scope="session")
def seeded_engine(engine: Engine) -> Engine:
    seed(engine, SCALES["small"])
    return engine
