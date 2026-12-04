from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Product, User


def distinct_values(session: Session, column) -> list[str]:
    """SELECT DISTINCT column ... ORDER BY column (cheap: these tables have ~1,000 rows)."""
    return list(session.scalars(select(column).distinct().order_by(column)))


def list_categories(session: Session) -> list[str]:
    return distinct_values(session, Product.category)


def list_brands(session: Session) -> list[str]:
    return distinct_values(session, Product.brand)


def list_countries(session: Session) -> list[str]:
    return distinct_values(session, User.country)
