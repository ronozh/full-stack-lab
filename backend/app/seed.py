"""Seed the database with fake but realistic, REPEATABLE data.

    python -m app.seed --scale small   # 50 users, 50 products, 2,000 transactions
    python -m app.seed --scale full    # 1,000 users, 1,000 products, 1,000,000 transactions

Two techniques, on purpose:
- users/products (small tables) are generated in Python with Faker and inserted through
  SQLAlchemy;
- transactions (1M rows) are generated INSIDE PostgreSQL with one INSERT ... SELECT over
  generate_series(). The rows never travel over the network, so it takes seconds instead of
  the minutes a million ORM objects would need.

The seed is idempotent: it TRUNCATEs the tables first, so running it twice is safe.
"""

import argparse
import random
import time
from dataclasses import dataclass
from datetime import UTC, datetime
from decimal import Decimal

from faker import Faker
from sqlalchemy import Engine, insert, text

from app.models import Product, User

CENT = Decimal("0.01")
SEED = 42  # fixed seed -> identical data on every machine (and stable tests)


@dataclass(frozen=True)
class Scale:
    users: int
    products: int
    transactions: int


SCALES = {
    "small": Scale(users=50, products=50, transactions=2_000),
    "full": Scale(users=1_000, products=1_000, transactions=1_000_000),
}

CATEGORIES = {
    "Electronics": ["Headphones", "Speaker", "Charger", "Keyboard", "Monitor", "Webcam"],
    "Books": ["Novel", "Cookbook", "Biography", "Atlas", "Comic", "Guide"],
    "Home": ["Lamp", "Cushion", "Rug", "Vase", "Clock", "Mirror"],
    "Garden": ["Hose", "Planter", "Shovel", "Seeds", "Gloves", "Sprinkler"],
    "Toys": ["Puzzle", "Robot", "Doll", "Blocks", "Kite", "Board Game"],
    "Sports": ["Yoga Mat", "Dumbbell", "Racket", "Ball", "Bottle", "Helmet"],
    "Beauty": ["Serum", "Shampoo", "Lipstick", "Perfume", "Lotion", "Brush"],
    "Clothing": ["T-Shirt", "Jacket", "Sneakers", "Scarf", "Jeans", "Hat"],
}
COUNTRIES = [
    "Australia", "Brazil", "Canada", "China", "France", "Germany", "India", "Japan",
    "Mexico", "New Zealand", "Singapore", "Spain", "United Kingdom", "United States",
]  # fmt: skip
TIER_WEIGHTS = {"bronze": 60, "silver": 30, "gold": 10}  # most customers are bronze
DATA_START = datetime(2024, 1, 1, tzinfo=UTC)
DATA_END = datetime(2026, 1, 1, tzinfo=UTC)


def _faker() -> Faker:
    fake = Faker("en_US")
    fake.seed_instance(SEED)
    return fake


def build_users(n: int) -> list[dict]:
    fake, rng = _faker(), random.Random(SEED)
    users = []
    for i in range(1, n + 1):
        name = fake.name()
        local_part = name.lower().replace(" ", ".").replace("'", "")
        users.append(
            {
                "name": name,
                # The running number guarantees uniqueness (the column has a UNIQUE constraint).
                "email": f"{local_part}.{i}@example.com",
                "tier": rng.choices(list(TIER_WEIGHTS), weights=list(TIER_WEIGHTS.values()))[0],
                "country": rng.choice(COUNTRIES),
                "created_at": fake.date_time_between(DATA_START, DATA_END, tzinfo=UTC),
            }
        )
    return users


def build_products(n: int) -> list[dict]:
    fake, rng = _faker(), random.Random(SEED)
    brands = [fake.unique.last_name() for _ in range(15)]
    products = []
    for _ in range(n):
        category = rng.choice(list(CATEGORIES))
        products.append(
            {
                "name": f"{fake.word().capitalize()} {rng.choice(CATEGORIES[category])}",
                "category": category,
                "brand": rng.choice(brands),
                "price": (Decimal(rng.randint(199, 49_999)) / 100).quantize(CENT),  # 1.99 .. 499.99
                "created_at": fake.date_time_between(DATA_START, DATA_END, tzinfo=UTC),
            }
        )
    return products


# One statement generates every transaction inside PostgreSQL.
# - generate_series(1, n) produces n rows; random() fills in the values;
# - ids 1..N are valid because TRUNCATE ... RESTART IDENTITY restarted the id sequences;
# - the JOIN to products lets us compute total_amount = price * quantity.
TRANSACTIONS_SQL = text(
    """
    INSERT INTO transactions (user_id, product_id, quantity, total_amount, status, created_at)
    SELECT
        s.user_id,
        p.id,
        s.quantity,
        p.price * s.quantity,
        CASE
            WHEN s.r < 0.10 THEN 'pending'
            WHEN s.r < 0.55 THEN 'paid'
            WHEN s.r < 0.92 THEN 'shipped'
            ELSE 'cancelled'
        END,
        :start + random() * (:end - :start)
    FROM (
        SELECT
            1 + floor(random() * :n_users)::int    AS user_id,
            1 + floor(random() * :n_products)::int AS product_id,
            1 + floor(random() * 5)::int           AS quantity,
            random()                               AS r
        FROM generate_series(1, :n_transactions)
    ) AS s
    JOIN products AS p ON p.id = s.product_id
    """
)


def seed(engine: Engine, scale: Scale) -> None:
    # engine.begin() = one database transaction: if anything fails, nothing is half-seeded.
    with engine.begin() as conn:
        conn.execute(text("TRUNCATE transactions, users, products RESTART IDENTITY CASCADE"))
        conn.execute(insert(User), build_users(scale.users))
        conn.execute(insert(Product), build_products(scale.products))
        # setseed() makes PostgreSQL's random() repeatable for the rest of this session.
        conn.execute(text("SELECT setseed(0.42)"))
        conn.execute(
            TRANSACTIONS_SQL,
            {
                "n_users": scale.users,
                "n_products": scale.products,
                "n_transactions": scale.transactions,
                "start": DATA_START,
                "end": DATA_END,
            },
        )
        # Refresh the planner's statistics so it picks good query plans right away.
        conn.execute(text("ANALYZE users, products, transactions"))


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Seed the database with fake data.")
    parser.add_argument("--scale", choices=sorted(SCALES), default="full")
    return parser.parse_args(argv)


def main() -> None:
    from app.db import engine  # imported here so unit tests never need DATABASE_URL

    args = parse_args()
    scale = SCALES[args.scale]
    started = time.perf_counter()
    seed(engine, scale)
    print(
        f"Seeded {scale.users:,} users, {scale.products:,} products, "
        f"{scale.transactions:,} transactions in {time.perf_counter() - started:.1f}s"
    )


if __name__ == "__main__":
    main()
