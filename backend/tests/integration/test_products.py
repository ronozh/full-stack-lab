"""GET /api/products against the real (small-seeded) test database."""

from decimal import Decimal

from sqlalchemy import text


def fetch(client, **params):
    response = client.get("/api/products", params=params)
    assert response.status_code == 200, response.text
    return response.json()


def test_first_page_and_exact_total(client):
    body = fetch(client, page_size=20)

    assert body["total"] == 50
    assert len(body["items"]) == 20
    assert [p["id"] for p in body["items"]] == list(range(1, 21))  # default sort: id asc


def test_paging_through_everything_returns_each_row_exactly_once(client):
    # Sort by a column with many duplicates: the id tie-breaker keeps the order stable,
    # so OFFSET pages neither repeat nor skip rows.
    seen = []
    for page in range(1, 4):  # 50 rows / 20 per page = 3 pages
        seen += [
            p["id"] for p in fetch(client, page=page, page_size=20, sort_by="category")["items"]
        ]

    assert len(seen) == 50
    assert sorted(seen) == list(range(1, 51))


def test_page_past_the_end_is_empty_but_keeps_total(client):
    body = fetch(client, page=99, page_size=20)

    assert body["items"] == []
    assert body["total"] == 50


def test_sort_by_price_desc(client):
    prices = [
        Decimal(p["price"]) for p in fetch(client, sort_by="price", sort_order="desc")["items"]
    ]

    assert prices == sorted(prices, reverse=True)


def test_filters_match_sql(client, seeded_engine):
    with seeded_engine.connect() as conn:
        category, brand = conn.execute(
            text("SELECT category, brand FROM products ORDER BY id LIMIT 1")
        ).one()
        expected = conn.execute(
            text(
                "SELECT count(*) FROM products WHERE category = :c AND brand = :b"
                " AND price BETWEEN 10 AND 400"
            ),
            {"c": category, "b": brand},
        ).scalar_one()

    body = fetch(client, category=category, brand=brand, price_min=10, price_max=400)

    assert body["total"] == expected >= 1
    assert all(p["category"] == category and p["brand"] == brand for p in body["items"])
    assert all(10 <= Decimal(p["price"]) <= 400 for p in body["items"])


def test_name_contains_is_case_insensitive(client):
    first_name = fetch(client, page_size=1)["items"][0]["name"]
    fragment = first_name.split()[-1].upper()

    body = fetch(client, name=fragment)

    assert body["total"] >= 1
    assert all(fragment.lower() in p["name"].lower() for p in body["items"])


def test_filter_options_come_from_the_data(client):
    response = client.get("/api/filter-options")

    assert response.status_code == 200
    options = response.json()
    assert options["tiers"] == ["gold", "silver", "bronze"]
    assert options["statuses"] == ["pending", "paid", "shipped", "cancelled"]
    assert options["categories"] == sorted(options["categories"]) and options["categories"]
    assert options["brands"] and options["countries"]
