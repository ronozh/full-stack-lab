from datetime import datetime
from typing import Literal, Self

from pydantic import BaseModel, ConfigDict, model_validator

from app.schemas.common import DateFilter, FilterText, OffsetPageQuery, Tier, check_range

UserSortField = Literal["id", "name", "email", "tier", "country", "created_at"]


class UserListQuery(OffsetPageQuery):
    sort_by: UserSortField = "id"
    name: FilterText | None = None
    tier: Tier | None = None
    country: FilterText | None = None
    created_from: DateFilter | None = None  # inclusive
    created_to: DateFilter | None = None  # inclusive (the whole day)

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
