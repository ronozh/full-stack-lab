from fastapi.testclient import TestClient

from app.main import app
from app.schemas.filter_options import FilterOptions
from app.services.filter_options import get_filter_options_service


class FakeFilterOptionsService:
    def get_options(self) -> FilterOptions:
        return FilterOptions(
            tiers=["gold"], categories=["Books"], brands=["Hill"], countries=["Spain"],
            statuses=["paid"],
        )  # fmt: skip


def test_filter_options_shape():
    app.dependency_overrides[get_filter_options_service] = FakeFilterOptionsService
    try:
        response = TestClient(app).get("/api/filter-options")
    finally:
        app.dependency_overrides.clear()

    assert response.status_code == 200
    assert response.json() == {
        "tiers": ["gold"],
        "categories": ["Books"],
        "brands": ["Hill"],
        "countries": ["Spain"],
        "statuses": ["paid"],
    }
