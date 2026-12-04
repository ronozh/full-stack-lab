from datetime import date
from typing import get_args

import pytest
from pydantic import ValidationError

from app.pagination import Cursor, encode_cursor
from app.repositories.transactions import SORT_COLUMNS, build_filters
from app.schemas.transactions import TransactionListQuery, TransactionSortField


def sql(expr) -> str:
    return str(expr.compile(compile_kwargs={"literal_binds": True}))


def test_defaults_newest_first():
    q = TransactionListQuery()
    assert (q.sort_by, q.sort_order, q.direction, q.cursor) == ("created_at", "desc", "next", None)


def test_transaction_filters():
    clauses = build_filters(
        TransactionListQuery(
            date_from=date(2025, 1, 1),
            date_to=date(2025, 1, 31),
            user_tier="gold",
            product_category="Books",
            status="paid",
            user_id=7,
        )
    )

    assert [sql(c) for c in clauses] == [
        "transactions.created_at >= '2025-01-01'",
        "transactions.created_at < '2025-02-01'",
        "users.tier = 'gold'",
        "products.category = 'Books'",
        "transactions.status = 'paid'",
        "transactions.user_id = 7",
    ]


def test_only_keyset_friendly_columns_are_sortable():
    # Each sort field needs a (column, id) index for keyset pagination to stay fast.
    assert (
        set(get_args(TransactionSortField))
        == set(SORT_COLUMNS)
        == {
            "created_at",
            "total_amount",
        }
    )


@pytest.mark.parametrize(
    "params",
    [
        {"sort_by": "id"},
        {"status": "lost"},
        {"direction": "prev"},  # going back needs a cursor
        {"cursor": "garbage"},
        {"date_from": date(2025, 2, 1), "date_to": date(2025, 1, 1)},
        # a cursor made for one sort cannot be used with another
        {
            "sort_by": "total_amount",
            "cursor": encode_cursor(Cursor(sort_by="created_at", value="x", id=1)),
        },
    ],
)
def test_invalid_queries(params):
    with pytest.raises(ValidationError):
        TransactionListQuery(**params)
