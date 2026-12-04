"""Schema pieces shared by every list endpoint.

Extracted in Milestone 4, when Users became the SECOND endpoint needing them: with two
real examples we could see exactly what is common (paging, sort order, the page envelope,
range validation) and what is not (sort fields, filters).
"""

from datetime import date
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field

SortOrder = Literal["asc", "desc"]
Tier = Literal["gold", "silver", "bronze"]

# Input bounds. Without them, some values pass validation but crash later in the
# database with a 500 instead of a clear 422:
INT4_MAX = 2_147_483_647  # largest value of a PostgreSQL `integer` column (our ids)
# Free-text filter: bounded length, and no NUL bytes (PostgreSQL text cannot store them).
FilterText = Annotated[str, Field(max_length=100, pattern=r"^[^\x00]*$")]
# An inclusive "to" date becomes "< to + 1 day" in SQL, so the last day must stay valid.
DateFilter = Annotated[date, Field(le=date(9999, 12, 30))]


class OffsetPageQuery(BaseModel):
    """Base for OFFSET-paginated list queries. Subclasses add `sort_by` and their filters."""

    model_config = ConfigDict(extra="forbid")  # unknown query parameters -> 422

    page: int = Field(1, ge=1, le=1_000_000)
    page_size: int = Field(100, ge=1, le=500)
    sort_order: SortOrder = "asc"


class OffsetPage[T](BaseModel):
    """Generic response envelope: OffsetPage[ProductOut], OffsetPage[UserOut], ..."""

    items: list[T]
    total: int  # exact number of rows matching the filters
    page: int
    page_size: int


def check_range(low, high, low_name: str, high_name: str) -> None:
    """Raise a validation error (-> HTTP 422) if both bounds are set and inverted."""
    if low is not None and high is not None and low > high:
        raise ValueError(f"{low_name} must be less than or equal to {high_name}")


class KeysetPage[T](BaseModel):
    """Response envelope for KEYSET (cursor) pagination.

    There are no page numbers: the client sends back `next_cursor` or `prev_cursor`.
    The total is "capped": we count at most 10,001 rows, because an exact count(*) over
    a million rows would be slower than fetching the page itself.
    """

    items: list[T]
    next_cursor: str | None  # None = this is the last page
    prev_cursor: str | None  # None = this is the first page
    total_capped: int  # min(real total, 10,000)
    is_capped: bool  # True = there are MORE than total_capped rows ("10,000+")
