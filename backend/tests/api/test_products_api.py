"""API tests for GET /api/products.

The real ProductService talks to the database. Here we swap it for a fake through
FastAPI's dependency_overrides, so these tests check ONLY the HTTP layer:
routing, query-parameter validation, status codes and the response shape.
"""

from datetime import UTC, datetime
from decimal import Decimal

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.schemas.products import ProductListQuery, ProductOut, ProductPage
from app.services.products import get_product_service


class FakeProductService:
    def __init__(self):
        self.received: ProductListQuery | None = None

    def list_products(self, query: ProductListQuery) -> ProductPage:
        self.received = query
        item = ProductOut(
            id=1,
            name="Lamp",
            category="Home",
            brand="Hill",
            price=Decimal("9.99"),
            created_at=datetime(2025, 1, 1, tzinfo=UTC),
        )
        return ProductPage(items=[item], total=1, page=query.page, page_size=query.page_size)


@pytest.fixture
def fake_service():
    fake = FakeProductService()
    app.dependency_overrides[get_product_service] = lambda: fake
    yield fake
    app.dependency_overrides.clear()


client = TestClient(app)


def test_list_products_returns_page_shape(fake_service):
    response = client.get("/api/products")

    assert response.status_code == 200
    body = response.json()
    assert set(body) == {"items", "total", "page", "page_size"}
    assert body["items"][0] == {
        "id": 1,
        "name": "Lamp",
        "category": "Home",
        "brand": "Hill",
        "price": "9.99",  # money is sent as a string to keep it exact
        "created_at": "2025-01-01T00:00:00Z",
    }
    assert (body["page"], body["page_size"]) == (1, 100)  # defaults


def test_query_params_reach_the_service(fake_service):
    client.get(
        "/api/products",
        params={
            "page": 3,
            "page_size": 300,
            "sort_by": "price",
            "sort_order": "desc",
            "name": "lamp",
            "category": "Home",
            "price_min": "5",
        },
    )

    q = fake_service.received
    assert (q.page, q.page_size, q.sort_by, q.sort_order) == (3, 300, "price", "desc")
    assert (q.name, q.category, q.price_min) == ("lamp", "Home", Decimal("5"))


@pytest.mark.parametrize(
    "params",
    [
        {"sort_by": "password"},  # not in the sort whitelist
        {"sort_order": "sideways"},
        {"page": 0},
        {"page_size": 0},
        {"page_size": 501},
        {"price_min": "20", "price_max": "10"},  # inverted range
        {"colour": "red"},  # unknown parameter (typo protection)
        {"page": 10**20},  # OFFSET would overflow
        {"name": "a\x00b"},  # NUL byte
        {"name": "x" * 101},  # too long
    ],
)
def test_invalid_params_are_rejected_with_422(fake_service, params):
    response = client.get("/api/products", params=params)

    assert response.status_code == 422
    assert fake_service.received is None  # validation stops the request before the service
