"""Unit tests for the shared OFFSET pagination helpers (app/pagination.py)."""

import pytest

from app.models import Product
from app.pagination import offset_for, sort_with_tiebreaker


def sql(clauses) -> list[str]:
    return [str(c.compile(compile_kwargs={"literal_binds": True})) for c in clauses]


@pytest.mark.parametrize(
    ("page", "page_size", "expected"),
    [(1, 100, 0), (2, 100, 100), (3, 300, 600), (10, 500, 4500)],
)
def test_offset_for(page, page_size, expected):
    assert offset_for(page, page_size) == expected


def test_sort_with_tiebreaker_ascending():
    assert sql(sort_with_tiebreaker(Product.price, Product.id, "asc")) == [
        "products.price ASC",
        "products.id ASC",
    ]


def test_sort_with_tiebreaker_descending():
    assert sql(sort_with_tiebreaker(Product.price, Product.id, "desc")) == [
        "products.price DESC",
        "products.id DESC",
    ]
