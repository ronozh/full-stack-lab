from sqlalchemy import text

from app.seed import SCALES, seed


def count(engine, table: str) -> int:
    with engine.connect() as conn:
        return conn.execute(text(f"SELECT count(*) FROM {table}")).scalar_one()


def test_small_seed_inserts_expected_row_counts(seeded_engine):
    assert count(seeded_engine, "users") == 50
    assert count(seeded_engine, "products") == 50
    assert count(seeded_engine, "transactions") == 2_000


def test_seed_is_idempotent(seeded_engine):
    seed(seeded_engine, SCALES["small"])  # run it a second time

    assert count(seeded_engine, "users") == 50
    assert count(seeded_engine, "transactions") == 2_000


def test_transactions_are_consistent_with_products(seeded_engine):
    with seeded_engine.connect() as conn:
        mismatches = conn.execute(
            text(
                """
                SELECT count(*) FROM transactions t
                JOIN products p ON p.id = t.product_id
                WHERE t.total_amount <> p.price * t.quantity
                   OR t.quantity NOT BETWEEN 1 AND 5
                """
            )
        ).scalar_one()
        statuses = set(conn.execute(text("SELECT DISTINCT status FROM transactions")).scalars())

    assert mismatches == 0
    assert statuses == {"pending", "paid", "shipped", "cancelled"}
