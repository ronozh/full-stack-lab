"""Unit tests for turning a validated query into SQL pieces (no database needed).

We compile SQLAlchemy expressions to SQL text with literal values, which lets us check
the generated WHERE clauses without running them.
"""

from decimal import Decimal
from typing import get_args

from app.repositories.products import SORT_COLUMNS, build_filters
from app.schemas.products import ProductListQuery, ProductSortField


def sql(expr) -> str:
    return str(expr.compile(compile_kwargs={"literal_binds": True}))


def test_no_filters_when_query_is_empty():
    assert build_filters(ProductListQuery()) == []


def test_name_filter_is_case_insensitive_contains_and_escapes_wildcards():
    (clause,) = build_filters(ProductListQuery(name="50%_off"))

    # icontains -> lower(name) LIKE lower('%...%'); "%" and "_" typed by the user are
    # escaped so they match literally instead of acting as SQL wildcards.
    assert sql(clause) == "lower(products.name) LIKE '%' || lower('50/%/_off') || '%' ESCAPE '/'"


def test_exact_and_range_filters():
    clauses = build_filters(
        ProductListQuery(
            category="Books", brand="Hill", price_min=Decimal("10"), price_max=Decimal("20")
        )
    )

    assert [sql(c) for c in clauses] == [
        "products.category = 'Books'",
        "products.brand = 'Hill'",
        "products.price >= 10",
        "products.price <= 20",
    ]


def test_every_whitelisted_sort_field_maps_to_a_column():
    # The Literal type (what the API accepts) and the mapping (what the DB can sort by)
    # must never drift apart.
    assert set(get_args(ProductSortField)) == set(SORT_COLUMNS)
