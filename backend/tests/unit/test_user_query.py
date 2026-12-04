from datetime import date
from typing import get_args

import pytest
from pydantic import ValidationError

from app.repositories.users import SORT_COLUMNS, build_filters
from app.schemas.users import UserListQuery, UserSortField


def sql(expr) -> str:
    return str(expr.compile(compile_kwargs={"literal_binds": True}))


def test_user_filters():
    clauses = build_filters(
        UserListQuery(
            name="ann",
            tier="gold",
            country="Spain",
            created_from=date(2025, 1, 1),
            created_to=date(2025, 1, 31),
        )
    )

    assert [sql(c) for c in clauses] == [
        "lower(users.name) LIKE '%' || lower('ann') || '%' ESCAPE '/'",
        "users.tier = 'gold'",
        "users.country = 'Spain'",
        "users.created_at >= '2025-01-01'",
        # "to" is inclusive: everything before the START of the next day
        "users.created_at < '2025-02-01'",
    ]


def test_tier_must_be_a_known_value():
    with pytest.raises(ValidationError):
        UserListQuery(tier="platinum")


def test_created_range_must_not_be_inverted():
    with pytest.raises(ValidationError):
        UserListQuery(created_from=date(2025, 2, 1), created_to=date(2025, 1, 1))


def test_every_whitelisted_sort_field_maps_to_a_column():
    assert set(get_args(UserSortField)) == set(SORT_COLUMNS)
