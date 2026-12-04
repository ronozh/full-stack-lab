"""Unit tests for the pure, in-Python part of the seed (no database involved)."""

import pytest

from app.models import TIERS
from app.seed import CATEGORIES, SCALES, build_products, build_users, parse_args


def test_scales_match_the_spec():
    assert (SCALES["small"].users, SCALES["small"].products, SCALES["small"].transactions) == (
        50,
        50,
        2_000,
    )
    assert (SCALES["full"].users, SCALES["full"].products, SCALES["full"].transactions) == (
        1_000,
        1_000,
        1_000_000,
    )


def test_build_users_creates_valid_rows_with_unique_emails():
    users = build_users(200)

    assert len(users) == 200
    assert len({u["email"] for u in users}) == 200
    assert {u["tier"] for u in users} <= set(TIERS)
    assert all(u["name"] and u["country"] and u["created_at"] for u in users)


def test_build_users_is_deterministic():
    # A fixed Faker seed means everyone who runs the seed gets exactly the same data.
    assert build_users(20) == build_users(20)


def test_build_products_creates_valid_rows():
    products = build_products(100)

    assert len(products) == 100
    assert all(p["category"] in CATEGORIES for p in products)
    assert all(p["price"] > 0 and p["price"].as_tuple().exponent == -2 for p in products)
    assert build_products(10) == build_products(10)


def test_cli_defaults_to_full_scale_and_accepts_small():
    assert parse_args([]).scale == "full"
    assert parse_args(["--scale", "small"]).scale == "small"
    with pytest.raises(SystemExit):
        parse_args(["--scale", "huge"])
