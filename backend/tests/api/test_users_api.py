from datetime import UTC, date, datetime

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.schemas.common import OffsetPage
from app.schemas.users import UserListQuery, UserOut
from app.services.users import get_user_service


class FakeUserService:
    def __init__(self):
        self.received: UserListQuery | None = None

    def list_users(self, query: UserListQuery) -> OffsetPage[UserOut]:
        self.received = query
        user = UserOut(
            id=7,
            name="Ann Lee",
            email="ann.lee.7@example.com",
            tier="gold",
            country="Spain",
            created_at=datetime(2025, 3, 1, tzinfo=UTC),
        )
        return OffsetPage(items=[user], total=1, page=query.page, page_size=query.page_size)


@pytest.fixture
def fake_service():
    fake = FakeUserService()
    app.dependency_overrides[get_user_service] = lambda: fake
    yield fake
    app.dependency_overrides.clear()


client = TestClient(app)


def test_list_users_shape(fake_service):
    response = client.get("/api/users")

    assert response.status_code == 200
    body = response.json()
    assert set(body) == {"items", "total", "page", "page_size"}
    assert set(body["items"][0]) == {"id", "name", "email", "tier", "country", "created_at"}


def test_user_filters_reach_the_service(fake_service):
    client.get(
        "/api/users",
        params={"tier": "silver", "country": "Japan", "created_from": "2025-01-01",
                "sort_by": "email", "sort_order": "desc"},
    )  # fmt: skip

    q = fake_service.received
    assert (q.tier, q.country, q.created_from) == ("silver", "Japan", date(2025, 1, 1))
    assert (q.sort_by, q.sort_order) == ("email", "desc")


@pytest.mark.parametrize(
    "params",
    [
        {"sort_by": "password"},
        {"tier": "platinum"},
        {"created_from": "not-a-date"},
        {"created_from": "2025-02-01", "created_to": "2025-01-01"},
        {"page_size": 1000},
        {"created_to": "9999-12-31"},
        {"country": "a\x00b"},
    ],
)
def test_invalid_user_params_are_rejected(fake_service, params):
    assert client.get("/api/users", params=params).status_code == 422
    assert fake_service.received is None
