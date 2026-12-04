"""Unit tests for the KEYSET pagination helpers in app/pagination.py."""

import base64

import pytest

from app.models import Transaction
from app.pagination import (
    Cursor,
    InvalidCursorError,
    cap_count,
    decode_cursor,
    encode_cursor,
    keyset_condition,
    keyset_order,
)


def sql(clause) -> str:
    return str(clause.compile())


def test_cursor_round_trip():
    cursor = Cursor(sort_by="total_amount", value="12.50", id=42)

    token = encode_cursor(cursor)

    assert decode_cursor(token) == cursor


def test_cursor_is_opaque_url_safe_text():
    token = encode_cursor(Cursor(sort_by="created_at", value="2025-01-01T00:00:00+00:00", id=7))

    assert token.isascii() and not set(token) & set("+/= ")  # safe inside a query string
    assert "created_at" not in token  # clients should not parse or build cursors


@pytest.mark.parametrize(
    "token",
    [
        "not base64!!",
        base64.urlsafe_b64encode(b"not json").decode(),
        base64.urlsafe_b64encode(b'{"s": "created_at"}').decode(),  # missing keys
        base64.urlsafe_b64encode(b'{"s": "created_at", "v": "x", "id": "seven"}').decode(),
    ],
)
def test_decode_rejects_malformed_cursors(token):
    with pytest.raises(InvalidCursorError):
        decode_cursor(token)


# Row-value comparison: (sort_value, id) compared as a pair, so ties on sort_value are
# broken by id. Which operator we need depends on sort order AND paging direction.
@pytest.mark.parametrize(
    ("sort_order", "direction", "operator"),
    [("desc", "next", "<"), ("desc", "prev", ">"), ("asc", "next", ">"), ("asc", "prev", "<")],
)
def test_keyset_condition_uses_row_value_comparison(sort_order, direction, operator):
    clause = keyset_condition(
        Transaction.created_at, Transaction.id, "v", 1, sort_order=sort_order, direction=direction
    )

    assert sql(clause) == (
        f"(transactions.created_at, transactions.id) {operator} (:param_1, :param_2)"
    )


def test_keyset_order_is_reversed_when_going_back():
    forward = keyset_order(Transaction.total_amount, Transaction.id, "desc", "next")
    backward = keyset_order(Transaction.total_amount, Transaction.id, "desc", "prev")

    assert [sql(c) for c in forward] == ["transactions.total_amount DESC", "transactions.id DESC"]
    assert [sql(c) for c in backward] == ["transactions.total_amount ASC", "transactions.id ASC"]


@pytest.mark.parametrize(
    ("counted", "expected"),
    [(0, (0, False)), (9_999, (9_999, False)), (10_000, (10_000, False)), (10_001, (10_000, True))],
)
def test_cap_count(counted, expected):
    # The query counts at most cap + 1 rows: seeing cap + 1 means "more than cap".
    assert cap_count(counted, cap=10_000) == expected
