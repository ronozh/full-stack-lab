"""GET /api/users against the small-seeded test database (50 users)."""

from sqlalchemy import text


def fetch(client, **params):
    response = client.get("/api/users", params=params)
    assert response.status_code == 200, response.text
    return response.json()


def test_paging_through_all_users_sorted_by_tier(client):
    # tier has only 3 distinct values: a good stress test for the id tie-breaker
    seen = []
    for page in range(1, 6):  # 50 rows / 12 per page = 5 pages (last one has 2 rows)
        seen += [u["id"] for u in fetch(client, page=page, page_size=12, sort_by="tier")["items"]]

    assert sorted(seen) == list(range(1, 51))


def test_tier_and_country_filters_match_sql(client, seeded_engine):
    with seeded_engine.connect() as conn:
        tier, country = conn.execute(text("SELECT tier, country FROM users WHERE id = 1")).one()
        expected = conn.execute(
            text("SELECT count(*) FROM users WHERE tier = :t AND country = :c"),
            {"t": tier, "c": country},
        ).scalar_one()

    body = fetch(client, tier=tier, country=country)

    assert body["total"] == expected >= 1
    assert all(u["tier"] == tier and u["country"] == country for u in body["items"])


def test_created_date_range_is_inclusive(client, seeded_engine):
    with seeded_engine.connect() as conn:
        day = conn.execute(text("SELECT created_at::date FROM users WHERE id = 1")).scalar_one()

    body = fetch(client, created_from=day.isoformat(), created_to=day.isoformat())

    assert 1 in [u["id"] for u in body["items"]]  # a user created ON that day is included
    assert all(u["created_at"].startswith(day.isoformat()) for u in body["items"])
