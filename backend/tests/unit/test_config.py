"""Unit tests: pure logic, no network, no database. They run in milliseconds."""

from app.config import Settings


def test_settings_read_database_urls_from_environment(monkeypatch):
    # monkeypatch temporarily sets environment variables for this test only.
    monkeypatch.setenv("DATABASE_URL", "postgresql+psycopg://u:p@dbhost:5432/main")
    monkeypatch.setenv("TEST_DATABASE_URL", "postgresql+psycopg://u:p@testhost:5432/test")

    settings = Settings()

    assert settings.database_url.endswith("@dbhost:5432/main")
    assert settings.test_database_url.endswith("@testhost:5432/test")
