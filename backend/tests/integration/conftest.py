"""Shared fixtures for integration tests (pytest discovers conftest.py automatically).

Session-scoped fixtures run ONCE per test run: we rebuild the test database schema with
Alembic (the same migrations production would use) and load the small seed.
"""

import pytest
from alembic.config import Config
from fastapi.testclient import TestClient
from sqlalchemy import Engine, create_engine, text
from sqlalchemy.orm import Session

from alembic import command
from app.config import get_settings
from app.db import get_db
from app.main import app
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


@pytest.fixture(scope="session")
def client(seeded_engine: Engine) -> TestClient:
    """A TestClient whose requests use the seeded TEST database instead of the dev one."""

    def get_test_db():
        with Session(seeded_engine) as session:
            yield session

    app.dependency_overrides[get_db] = get_test_db
    yield TestClient(app)
    app.dependency_overrides.pop(get_db, None)
