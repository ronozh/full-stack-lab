"""Shared pagination helpers (OFFSET now; KEYSET is added in Milestone 5).

OFFSET pagination = "skip (page - 1) * page_size rows, return the next page_size".
Simple, allows jumping to any page, and gives an exact total - but PostgreSQL still has
to walk through every skipped row, so deep pages get slower as the table grows.
"""

from collections.abc import Sequence
from typing import Literal

from sqlalchemy import ColumnElement, Select, UnaryExpression, func, select
from sqlalchemy.orm import Session


def offset_for(page: int, page_size: int) -> int:
    return (page - 1) * page_size


def sort_with_tiebreaker(
    column: ColumnElement, id_column: ColumnElement, order: Literal["asc", "desc"]
) -> tuple[UnaryExpression, UnaryExpression]:
    """ORDER BY <column>, id in the same direction.

    The id makes the order unique. Without it, rows with equal values (same category,
    same tier, ...) may come back in a different order on each query and show up on two
    pages - or on none.
    """
    if order == "desc":
        return column.desc(), id_column.desc()
    return column.asc(), id_column.asc()


def paginate_offset(
    session: Session,
    stmt: Select,
    *,
    order_by: Sequence[ColumnElement],
    page: int,
    page_size: int,
) -> tuple[Sequence, int]:
    """Run `stmt` (a filtered SELECT) as one page, plus an exact count(*) of all matches."""
    total = session.scalar(select(func.count()).select_from(stmt.subquery())) or 0
    rows = session.scalars(
        stmt.order_by(*order_by).limit(page_size).offset(offset_for(page, page_size))
    ).all()
    return rows, total
