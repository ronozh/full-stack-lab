from datetime import date, datetime
from typing import Literal, Self

from pydantic import BaseModel, ConfigDict, model_validator

from app.schemas.common import OffsetPageQuery, check_range

UserSortField = Literal["id", "name", "email", "tier", "country", "created_at"]
Tier = Literal["gold", "silver", "bronze"]


class UserListQuery(OffsetPageQuery):
    sort_by: UserSortField = "id"
    name: str | None = None
    tier: Tier | None = None
    country: str | None = None
    created_from: date | None = None  # inclusive
    created_to: date | None = None  # inclusive (the whole day)

    @model_validator(mode="after")
    def check_created_range(self) -> Self:
        check_range(self.created_from, self.created_to, "created_from", "created_to")
        return self


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    email: str
    tier: str
    country: str
    created_at: datetime
