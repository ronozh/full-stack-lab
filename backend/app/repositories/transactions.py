from datetime import datetime, timedelta
from decimal import Decimal

from sqlalchemy import ColumnElement, Select, select
from sqlalchemy.orm import Session

from app import pagination
from app.models import Product, Transaction, User
from app.pagination import KeysetSlice, decode_cursor, paginate_keyset
from app.schemas.transactions import TransactionListQuery, TransactionSortField

SORT_COLUMNS: dict[TransactionSortField, ColumnElement] = {
    "created_at": Transaction.created_at,
    "total_amount": Transaction.total_amount,
}

# The cursor stores the sort value as text; turn it back into the column's Python type.
CURSOR_VALUE_PARSERS = {
    "created_at": datetime.fromisoformat,
    "total_amount": Decimal,
}


def _joined() -> Select:
    """transactions JOIN users JOIN products, selecting flat, labeled columns."""
    return (
        select(
            Transaction.id,
            Transaction.created_at,
            Transaction.user_id,
            User.name.label("user_name"),
            User.tier.label("user_tier"),
            Transaction.product_id,
            Product.name.label("product_name"),
            Product.category.label("product_category"),
            Transaction.quantity,
            Transaction.total_amount,
            Transaction.status,
        )
        .join(User, User.id == Transaction.user_id)
        .join(Product, Product.id == Transaction.product_id)
    )


def build_filters(query: TransactionListQuery) -> list[ColumnElement[bool]]:
    conditions: list[ColumnElement[bool]] = []
    if query.date_from:
        conditions.append(Transaction.created_at >= query.date_from)
    if query.date_to:
        conditions.append(Transaction.created_at < query.date_to + timedelta(days=1))
    if query.user_tier:
        conditions.append(User.tier == query.user_tier)
    if query.product_category:
        conditions.append(Product.category == query.product_category)
    if query.status:
        conditions.append(Transaction.status == query.status)
    if query.user_id:
        conditions.append(Transaction.user_id == query.user_id)
    return conditions


def list_transactions(session: Session, query: TransactionListQuery) -> KeysetSlice:
    after = None
    if query.cursor:
        cursor = decode_cursor(query.cursor)  # already validated by the schema
        after = (CURSOR_VALUE_PARSERS[query.sort_by](cursor.value), cursor.id)

    return paginate_keyset(
        session,
        _joined().where(*build_filters(query)),
        column=SORT_COLUMNS[query.sort_by],
        id_column=Transaction.id,
        sort_order=query.sort_order,
        direction=query.direction,
        after=after,
        page_size=query.page_size,
    )


def count_capped(
    session: Session, query: TransactionListQuery, cap: int = pagination.COUNT_CAP
) -> tuple[int, bool]:
    """Count matching rows, but stop at cap + 1 (an exact count of 1M rows is slow)."""
    stmt = (
        select(Transaction.id)
        .join(User, User.id == Transaction.user_id)
        .join(Product, Product.id == Transaction.product_id)
        .where(*build_filters(query))
    )
    return pagination.count_capped(session, stmt, cap)
