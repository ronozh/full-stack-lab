from datetime import UTC, datetime
from decimal import Decimal

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.pagination import Cursor, encode_cursor
from app.schemas.common import KeysetPage
from app.schemas.transactions import TransactionListQuery, TransactionOut
from app.services.transactions import get_transaction_service


class FakeTransactionService:
    def __init__(self):
        self.received: TransactionListQuery | None = None

    def list_transactions(self, query: TransactionListQuery) -> KeysetPage[TransactionOut]:
        self.received = query
        item = TransactionOut(
            id=1, created_at=datetime(2025, 1, 1, tzinfo=UTC), user_id=2, user_name="Ann",
            user_tier="gold", product_id=3, product_name="Lamp", product_category="Home",
            quantity=2, total_amount=Decimal("19.98"), status="paid",
        )  # fmt: skip
        return KeysetPage(
            items=[item], next_cursor="abc", prev_cursor=None, total_capped=10_000, is_capped=True
        )


@pytest.fixture
def fake_service():
    fake = FakeTransactionService()
    app.dependency_overrides[get_transaction_service] = lambda: fake
    yield fake
    app.dependency_overrides.clear()


client = TestClient(app)


def test_transactions_response_shape(fake_service):
    response = client.get("/api/transactions")

    assert response.status_code == 200
    body = response.json()
    assert set(body) == {"items", "next_cursor", "prev_cursor", "total_capped", "is_capped"}
    assert set(body["items"][0]) == {
        "id", "created_at", "user_id", "user_name", "user_tier", "product_id", "product_name",
        "product_category", "quantity", "total_amount", "status",
    }  # fmt: skip
    assert (body["next_cursor"], body["prev_cursor"], body["is_capped"]) == ("abc", None, True)


def test_params_reach_the_service(fake_service):
    client.get(
        "/api/transactions",
        params={"sort_by": "total_amount", "sort_order": "asc", "page_size": 500,
                "status": "shipped", "user_tier": "gold", "product_category": "Books"},
    )  # fmt: skip

    q = fake_service.received
    assert (q.sort_by, q.sort_order, q.page_size) == ("total_amount", "asc", 500)
    assert (q.status, q.user_tier, q.product_category) == ("shipped", "gold", "Books")


@pytest.mark.parametrize(
    "params",
    [
        {"sort_by": "id"},  # not keyset-sortable
        {"sort_by": "user_name"},
        {"direction": "sideways"},
        {"direction": "prev"},  # no cursor
        {"cursor": "%%%"},
        {"page": 2},  # keyset has no page numbers
        {"user_id": "abc"},
        # values that used to slip through validation and crash later with a 500:
        {"cursor": encode_cursor(Cursor(sort_by="created_at", value="abc", id=1))},
        {
            "sort_by": "total_amount",
            "cursor": encode_cursor(Cursor(sort_by="total_amount", value="abc", id=1)),
        },
        {"cursor": encode_cursor(Cursor(sort_by="created_at", value="2025-01-01", id=10**12))},
        {"date_to": "9999-12-31"},  # date_to + 1 day would overflow
        {"user_id": 99_999_999_999},  # bigger than the int4 column
        {"product_category": "a\x00b"},  # PostgreSQL rejects NUL bytes in text
    ],
)
def test_invalid_params_are_rejected(fake_service, params):
    assert client.get("/api/transactions", params=params).status_code == 422
    assert fake_service.received is None
