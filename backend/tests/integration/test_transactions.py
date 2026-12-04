"""KEYSET pagination against the small-seeded test database (2,000 transactions).

The key property: following next_cursor from the first page to the last returns every
matching row exactly once, in exactly the order PostgreSQL's ORDER BY gives - and
following prev_cursor walks back over the same pages.
"""

import pytest
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.repositories.transactions import count_capped
from app.schemas.transactions import TransactionListQuery


def fetch(client, **params):
    response = client.get("/api/transactions", params=params)
    assert response.status_code == 200, response.text
    return response.json()


def walk_forward(client, **params):
    """Follow next_cursor until the end. Returns the list of pages."""
    pages = [fetch(client, **params)]
    while pages[-1]["next_cursor"]:
        pages.append(fetch(client, cursor=pages[-1]["next_cursor"], direction="next", **params))
    return pages


def ids(pages):
    return [t["id"] for page in pages for t in page["items"]]


def sql_ids(engine, order_by: str, where: str = "TRUE") -> list[int]:
    with engine.connect() as conn:
        return list(
            conn.execute(
                text(
                    "SELECT t.id FROM transactions t JOIN users u ON u.id = t.user_id"
                    f" JOIN products p ON p.id = t.product_id WHERE {where} ORDER BY {order_by}"
                )
            ).scalars()
        )


@pytest.mark.parametrize(
    ("sort_by", "sort_order", "order_by"),
    [
        ("created_at", "desc", "t.created_at DESC, t.id DESC"),
        ("created_at", "asc", "t.created_at ASC, t.id ASC"),
        # total_amount has MANY ties: only the id tie-breaker keeps pages correct
        ("total_amount", "asc", "t.total_amount ASC, t.id ASC"),
        ("total_amount", "desc", "t.total_amount DESC, t.id DESC"),
    ],
)
def test_walking_all_pages_returns_every_row_once_in_order(
    client, seeded_engine, sort_by, sort_order, order_by
):
    pages = walk_forward(client, sort_by=sort_by, sort_order=sort_order, page_size=300)

    assert len(pages) == 7  # 2,000 / 300 -> 6 full pages + 1 page of 200
    assert ids(pages) == sql_ids(seeded_engine, order_by)  # no duplicates, no gaps
    assert pages[0]["prev_cursor"] is None
    assert pages[-1]["next_cursor"] is None


def test_prev_cursor_walks_back_over_the_same_pages(client):
    forward = walk_forward(client, sort_by="total_amount", sort_order="desc", page_size=500)

    backward = [forward[-1]]
    while backward[-1]["prev_cursor"]:
        backward.append(
            fetch(
                client,
                cursor=backward[-1]["prev_cursor"],
                direction="prev",
                sort_by="total_amount",
                sort_order="desc",
                page_size=500,
            )
        )

    assert [p["items"] for p in reversed(backward)] == [p["items"] for p in forward]
    assert backward[-1]["prev_cursor"] is None  # back at the first page


def test_filters_work_together_with_keyset(client, seeded_engine):
    pages = walk_forward(client, status="paid", user_tier="silver", page_size=100)

    expected = sql_ids(
        seeded_engine, "t.created_at DESC, t.id DESC", "t.status = 'paid' AND u.tier = 'silver'"
    )
    assert ids(pages) == expected
    assert pages[0]["total_capped"] == len(expected)
    assert pages[0]["is_capped"] is False


def test_items_are_flattened_with_user_and_product_fields(client, seeded_engine):
    item = fetch(client, page_size=1)["items"][0]

    with seeded_engine.connect() as conn:
        row = conn.execute(
            text(
                "SELECT u.name, u.tier, p.name, p.category FROM transactions t"
                " JOIN users u ON u.id = t.user_id JOIN products p ON p.id = t.product_id"
                " WHERE t.id = :id"
            ),
            {"id": item["id"]},
        ).one()
    assert (
        item["user_name"],
        item["user_tier"],
        item["product_name"],
        item["product_category"],
    ) == tuple(row)


def test_count_is_capped(seeded_engine):
    with Session(seeded_engine) as session:
        assert count_capped(session, TransactionListQuery(), cap=500) == (500, True)
        assert count_capped(session, TransactionListQuery(), cap=5_000) == (2_000, False)
