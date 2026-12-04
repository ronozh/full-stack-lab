from sqlalchemy import inspect

from alembic import command
from app.config import get_settings
from app.seed import SCALES, seed
from tests.integration.conftest import alembic_config


def test_migrations_create_tables_and_keyset_indexes(engine):
    inspector = inspect(engine)

    assert {"users", "products", "transactions"} <= set(inspector.get_table_names())
    indexed_columns = {tuple(ix["column_names"]) for ix in inspector.get_indexes("transactions")}
    assert ("created_at", "id") in indexed_columns
    assert ("total_amount", "id") in indexed_columns
    assert {("user_id",), ("product_id",), ("status",)} <= indexed_columns
    assert any(uc["column_names"] == ["email"] for uc in inspector.get_unique_constraints("users"))


def test_migrations_downgrade_to_base_and_upgrade_again(engine):
    cfg = alembic_config(get_settings().test_database_url)

    command.downgrade(cfg, "base")
    assert "transactions" not in inspect(engine).get_table_names()

    command.upgrade(cfg, "head")
    assert "transactions" in inspect(engine).get_table_names()

    seed(engine, SCALES["small"])  # restore data for tests that run after this one
