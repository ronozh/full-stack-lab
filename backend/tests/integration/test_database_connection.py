"""Integration tests: talk to a REAL PostgreSQL (the `db-test` Compose service)."""

from sqlalchemy import create_engine, text

from app.config import get_settings


def test_can_connect_to_test_database():
    engine = create_engine(get_settings().test_database_url)

    with engine.connect() as conn:
        version = conn.execute(text("SHOW server_version")).scalar_one()

    assert version.startswith("19")
