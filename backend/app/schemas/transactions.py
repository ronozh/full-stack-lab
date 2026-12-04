from datetime import datetime
from decimal import Decimal
from typing import Literal, Self

from pydantic import BaseModel, ConfigDict, Field, model_validator

from app.pagination import InvalidCursorError, decode_cursor
from app.schemas.common import INT4_MAX, DateFilter, FilterText, SortOrder, Tier, check_range

# Only columns with a (column, id) index are sortable: keyset pagination relies on it.
TransactionSortField = Literal["created_at", "total_amount"]
Status = Literal["pending", "paid", "shipped", "cancelled"]

# The cursor stores the sort value as text; these turn it back into the column's type.
CURSOR_VALUE_PARSERS = {
    "created_at": datetime.fromisoformat,
    "total_amount": Decimal,
}


class TransactionListQuery(BaseModel):
    """Query parameters of GET /api/transactions (KEYSET pagination: no `page`)."""

    model_config = ConfigDict(extra="forbid")

    cursor: str | None = None  # opaque token from a previous response
    direction: Literal["next", "prev"] = "next"
    page_size: int = Field(100, ge=1, le=500)
    sort_by: TransactionSortField = "created_at"
    sort_order: SortOrder = "desc"  # newest first
    # Filters
    date_from: DateFilter | None = None
    date_to: DateFilter | None = None  # inclusive
    user_tier: Tier | None = None
    product_category: FilterText | None = None
    status: Status | None = None
    user_id: int | None = Field(None, ge=1, le=INT4_MAX)

    @model_validator(mode="after")
    def check_query(self) -> Self:
        check_range(self.date_from, self.date_to, "date_from", "date_to")
        if self.direction == "prev" and self.cursor is None:
            raise ValueError("direction 'prev' requires a cursor")
        if self.cursor is not None:
            try:
                cursor = decode_cursor(self.cursor)
            except InvalidCursorError as error:
                raise ValueError("cursor is not valid") from error
            if cursor.sort_by != self.sort_by:
                raise ValueError("cursor belongs to a different sort; start from the first page")
            # Check the value and id too, so a tampered cursor is a 422, not a crash in SQL.
            # (Decimal raises InvalidOperation, a subclass of ArithmeticError.)
            try:
                CURSOR_VALUE_PARSERS[self.sort_by](cursor.value)
            except (ValueError, ArithmeticError) as error:
                raise ValueError("cursor is not valid") from error
            if not 1 <= cursor.id <= INT4_MAX:
                raise ValueError("cursor is not valid")
        return self


class TransactionOut(BaseModel):
    """One transaction, FLATTENED with fields from the joined user and product."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    created_at: datetime
    user_id: int
    user_name: str
    user_tier: str
    product_id: int
    product_name: str
    product_category: str
    quantity: int
    total_amount: Decimal
    status: str
