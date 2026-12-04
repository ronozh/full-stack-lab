"""SQLAlchemy ORM models = Python classes mapped to database tables.

SQLAlchemy 2.x "typed" style: `Mapped[int]` tells both SQLAlchemy and your editor/type
checker the Python type of each column. Pydantic schemas (app/schemas/) are a SEPARATE
thing: they describe what the API sends and receives, not how rows are stored.
"""

from datetime import datetime
from decimal import Decimal

from sqlalchemy import CheckConstraint, DateTime, ForeignKey, Index, Numeric, String, func
from sqlalchemy.orm import Mapped, mapped_column

from app.db import Base

TIERS = ("gold", "silver", "bronze")
STATUSES = ("pending", "paid", "shipped", "cancelled")


def _in_list(column: str, values: tuple[str, ...]) -> str:
    return f"{column} IN ({', '.join(repr(v) for v in values)})"


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100))
    email: Mapped[str] = mapped_column(String(255), unique=True)
    tier: Mapped[str] = mapped_column(String(10))
    country: Mapped[str] = mapped_column(String(100))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    __table_args__ = (CheckConstraint(_in_list("tier", TIERS), name="tier_valid"),)


class Product(Base):
    __tablename__ = "products"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(200))
    category: Mapped[str] = mapped_column(String(50))
    brand: Mapped[str] = mapped_column(String(100))
    # Numeric (not float) for money: exact decimal arithmetic, no 0.1 + 0.2 surprises.
    price: Mapped[Decimal] = mapped_column(Numeric(10, 2))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())


class Transaction(Base):
    __tablename__ = "transactions"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    product_id: Mapped[int] = mapped_column(ForeignKey("products.id"), index=True)
    quantity: Mapped[int]
    total_amount: Mapped[Decimal] = mapped_column(Numeric(12, 2))
    status: Mapped[str] = mapped_column(String(10), index=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    __table_args__ = (
        CheckConstraint(_in_list("status", STATUSES), name="status_valid"),
        CheckConstraint("quantity > 0", name="quantity_positive"),
        # Composite indexes for KEYSET pagination: (sort column, id). The id makes every
        # position unique, so "give me rows after (value, id)" is always well defined.
        Index(None, "created_at", "id"),
        Index(None, "total_amount", "id"),
    )
