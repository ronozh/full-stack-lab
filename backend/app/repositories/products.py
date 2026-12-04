"""Repository = the only layer that builds SQL for products.

Everything database-specific (columns, WHERE clauses, ORDER BY, OFFSET) lives here, so
the service and router never need to know SQLAlchemy exists.
"""

from collections.abc import Sequence

from sqlalchemy import ColumnElement, func, select
from sqlalchemy.orm import Session

from app.models import Product
from app.schemas.products import ProductListQuery, ProductSortField

# Maps each whitelisted sort field to a real column.
SORT_COLUMNS: dict[ProductSortField, ColumnElement] = {
    "id": Product.id,
    "name": Product.name,
    "category": Product.category,
    "brand": Product.brand,
    "price": Product.price,
    "created_at": Product.created_at,
}


def build_filters(query: ProductListQuery) -> list[ColumnElement[bool]]:
    """Translate the optional filters into a list of WHERE conditions (ANDed together)."""
    conditions: list[ColumnElement[bool]] = []
    if query.name:
        # autoescape=True: a "%" or "_" typed by the user is matched literally.
        conditions.append(Product.name.icontains(query.name, autoescape=True))
    if query.category:
        conditions.append(Product.category == query.category)
    if query.brand:
        conditions.append(Product.brand == query.brand)
    if query.price_min is not None:
        conditions.append(Product.price >= query.price_min)
    if query.price_max is not None:
        conditions.append(Product.price <= query.price_max)
    return conditions


def list_products(session: Session, query: ProductListQuery) -> tuple[Sequence[Product], int]:
    """Return one page of products plus the exact total matching the filters."""
    conditions = build_filters(query)

    # 1) Exact total: SELECT count(*) FROM products WHERE ...
    total = session.scalar(select(func.count()).select_from(Product).where(*conditions)) or 0

    # 2) The page itself: ... ORDER BY <col>, id LIMIT page_size OFFSET (page-1)*page_size
    column = SORT_COLUMNS[query.sort_by]
    order = (
        (column.desc(), Product.id.desc()) if query.sort_order == "desc" else (column, Product.id)
    )
    rows = session.scalars(
        select(Product)
        .where(*conditions)
        # The id tie-breaker makes the order unique. Without it, rows with equal values
        # (e.g. same category) may swap between queries and show up on two pages.
        .order_by(*order)
        .limit(query.page_size)
        .offset((query.page - 1) * query.page_size)
    ).all()
    return rows, total
