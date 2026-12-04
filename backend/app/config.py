"""Application settings, loaded from environment variables by pydantic-settings.

pydantic-settings maps each field to an env var with the same name (case-insensitive),
validates the type, and fails fast at startup if a required value is missing.
"""

from functools import lru_cache

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    database_url: str
    test_database_url: str = ""


@lru_cache  # build Settings once and reuse it (reading env vars on every call is wasteful)
def get_settings() -> Settings:
    return Settings()
