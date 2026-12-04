"""Repository = the only layer that builds SQL for products.

Everything database-specific (columns, WHERE clauses, ORDER BY, OFFSET) lives here, so
the service and router never need to know SQLAlchemy exists.
"""

from collections.abc import Sequence

from sqlalchemy import ColumnElement, select
from sqlalchemy.orm import Session

from app.models import Product
from app.pagination import paginate_offset, sort_with_tiebreaker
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
    """One page of products plus the exact total matching the filters."""
    return paginate_offset(
        session,
        select(Product).where(*build_filters(query)),
        order_by=sort_with_tiebreaker(SORT_COLUMNS[query.sort_by], Product.id, query.sort_order),
        page=query.page,
        page_size=query.page_size,
    )
