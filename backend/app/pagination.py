"""Shared pagination helpers: OFFSET (products, users) and KEYSET (transactions).

OFFSET pagination = "skip (page - 1) * page_size rows, return the next page_size".
Simple, allows jumping to any page, and gives an exact total - but PostgreSQL still has
to walk through every skipped row, so deep pages get slower as the table grows.
"""

import base64
import json
from collections.abc import Sequence
from dataclasses import dataclass
from datetime import datetime
from typing import Any, Literal

from sqlalchemy import ColumnElement, Select, UnaryExpression, func, select, tuple_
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


# --------------------------------------------------------------------------- KEYSET
# KEYSET (cursor) pagination = "give me the next page_size rows AFTER this row".
# Instead of OFFSET we remember the last row's (sort value, id) and ask for rows past it:
#
#     WHERE (created_at, id) < (:last_created_at, :last_id)
#     ORDER BY created_at DESC, id DESC
#     LIMIT :page_size
#
# With an index on (created_at, id) PostgreSQL jumps straight to that position, so page
# 10,000 is as fast as page 1. The price: no "jump to page N" and no cheap exact total.

COUNT_CAP = 10_000


@dataclass(frozen=True)
class Cursor:
    sort_by: str  # which column `value` belongs to
    value: str  # the sort column's value of the boundary row, as text
    id: int  # the boundary row's id (the tie-breaker)


class InvalidCursorError(ValueError):
    pass


def encode_cursor(cursor: Cursor) -> str:
    """Cursor -> opaque, URL-safe token. Clients treat it as a black box."""
    payload = json.dumps({"s": cursor.sort_by, "v": cursor.value, "id": cursor.id})
    return base64.urlsafe_b64encode(payload.encode()).decode().rstrip("=")


def decode_cursor(token: str) -> Cursor:
    try:
        padded = token + "=" * (-len(token) % 4)
        data = json.loads(base64.b64decode(padded, altchars=b"-_", validate=True))
        sort_by, value, row_id = data["s"], data["v"], data["id"]
    except (ValueError, TypeError, KeyError) as error:  # binascii/JSON errors are ValueErrors
        raise InvalidCursorError("invalid cursor") from error
    valid = isinstance(sort_by, str) and isinstance(value, str)
    if not valid or not isinstance(row_id, int) or isinstance(row_id, bool):
        raise InvalidCursorError("invalid cursor")
    return Cursor(sort_by=sort_by, value=value, id=row_id)


def to_cursor_value(value: object) -> str:
    """Datetimes as ISO 8601 (round-trips exactly), everything else (Decimal) via str()."""
    return value.isoformat() if isinstance(value, datetime) else str(value)


def _moves_up(sort_order: Literal["asc", "desc"], direction: Literal["next", "prev"]) -> bool:
    """True if this page lies at HIGHER (value, id) than the cursor."""
    return (sort_order == "asc") == (direction == "next")


def keyset_condition(
    column: ColumnElement,
    id_column: ColumnElement,
    value: Any,
    row_id: int,
    *,
    sort_order: Literal["asc", "desc"],
    direction: Literal["next", "prev"],
) -> ColumnElement[bool]:
    """Row-value comparison: (column, id) > (value, row_id), or < depending on direction.

    Comparing the PAIR handles ties: rows with the same value are ordered by id.
    """
    row, boundary = tuple_(column, id_column), tuple_(value, row_id)
    return row > boundary if _moves_up(sort_order, direction) else row < boundary


def keyset_order(
    column: ColumnElement,
    id_column: ColumnElement,
    sort_order: Literal["asc", "desc"],
    direction: Literal["next", "prev"],
) -> tuple[UnaryExpression, UnaryExpression]:
    """Going BACK we read the index the other way round (and reverse the rows later)."""
    flipped: Literal["asc", "desc"] = "desc" if sort_order == "asc" else "asc"
    return sort_with_tiebreaker(column, id_column, sort_order if direction == "next" else flipped)


@dataclass
class KeysetSlice:
    rows: list
    has_prev: bool
    has_next: bool


def paginate_keyset(
    session: Session,
    stmt: Select,
    *,
    column: ColumnElement,
    id_column: ColumnElement,
    sort_order: Literal["asc", "desc"],
    direction: Literal["next", "prev"],
    after: tuple[Any, int] | None,
    page_size: int,
) -> KeysetSlice:
    """Fetch one page relative to `after` = (sort value, id) of the cursor row."""
    if after is not None:
        value, row_id = after
        stmt = stmt.where(
            keyset_condition(
                column, id_column, value, row_id, sort_order=sort_order, direction=direction
            )
        )
    # Ask for ONE extra row: if it exists, there is another page beyond this one.
    stmt = stmt.order_by(*keyset_order(column, id_column, sort_order, direction))
    rows = list(session.execute(stmt.limit(page_size + 1)).all())
    has_more = len(rows) > page_size
    rows = rows[:page_size]

    # Known limitation: if rows were deleted after a cursor was issued, a page can come back
    # empty and both cursors are None. Fine for this read-only admin; the UI can reload.
    if after is None:  # first page
        return KeysetSlice(rows=rows, has_prev=False, has_next=has_more)
    if direction == "next":  # we came from an earlier page, so one exists
        return KeysetSlice(rows=rows, has_prev=True, has_next=has_more)
    rows.reverse()  # "prev" read the rows backwards; put them back in display order
    return KeysetSlice(rows=rows, has_prev=has_more, has_next=True)


def cap_count(counted: int, cap: int = COUNT_CAP) -> tuple[int, bool]:
    """`counted` came from a query LIMITed to cap + 1 rows. Returns (total, is_capped)."""
    return min(counted, cap), counted > cap


def count_capped(session: Session, stmt: Select, cap: int = COUNT_CAP) -> tuple[int, bool]:
    """SELECT count(*) FROM (<stmt> LIMIT cap + 1): stops counting after cap + 1 rows."""
    counted = session.scalar(select(func.count()).select_from(stmt.limit(cap + 1).subquery()))
    return cap_count(counted or 0, cap)
