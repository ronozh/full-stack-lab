from collections.abc import Sequence
from datetime import timedelta

from sqlalchemy import ColumnElement, select
from sqlalchemy.orm import Session

from app.models import User
from app.pagination import paginate_offset, sort_with_tiebreaker
from app.schemas.users import UserListQuery, UserSortField

SORT_COLUMNS: dict[UserSortField, ColumnElement] = {
    "id": User.id,
    "name": User.name,
    "email": User.email,
    "tier": User.tier,
    "country": User.country,
    "created_at": User.created_at,
}


def build_filters(query: UserListQuery) -> list[ColumnElement[bool]]:
    conditions: list[ColumnElement[bool]] = []
    if query.name:
        conditions.append(User.name.icontains(query.name, autoescape=True))
    if query.tier:
        conditions.append(User.tier == query.tier)
    if query.country:
        conditions.append(User.country == query.country)
    if query.created_from:
        conditions.append(User.created_at >= query.created_from)
    if query.created_to:
        # created_at is a timestamp: "<= 2025-01-31" would mean "<= midnight" and miss the
        # rest of that day, so we compare with the start of the NEXT day instead.
        conditions.append(User.created_at < query.created_to + timedelta(days=1))
    return conditions


def list_users(session: Session, query: UserListQuery) -> tuple[Sequence[User], int]:
    return paginate_offset(
        session,
        select(User).where(*build_filters(query)),
        order_by=sort_with_tiebreaker(SORT_COLUMNS[query.sort_by], User.id, query.sort_order),
        page=query.page,
        page_size=query.page_size,
    )
