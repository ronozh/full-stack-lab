"""Pydantic schemas for products: the API's CONTRACT (inputs and outputs).

SQLAlchemy models (app/models.py) describe how data is STORED; these schemas describe
what goes over HTTP. Keeping them separate means we can change one without the other.
"""

from datetime import datetime
from decimal import Decimal
from typing import Literal, Self

from pydantic import BaseModel, ConfigDict, Field, model_validator

# The sort WHITELIST. A Literal type makes FastAPI reject anything else with a 422,
# so user input can never pick an arbitrary column (or inject SQL) via sort_by.
ProductSortField = Literal["id", "name", "category", "brand", "price", "created_at"]
SortOrder = Literal["asc", "desc"]


class ProductListQuery(BaseModel):
    """Query-string parameters of GET /api/products, validated as one object."""

    # Unknown parameters are an error (422) instead of being silently ignored.
    model_config = ConfigDict(extra="forbid")

    page: int = Field(1, ge=1)
    page_size: int = Field(100, ge=1, le=500)
    sort_by: ProductSortField = "id"
    sort_order: SortOrder = "asc"
    # Filters (all optional)
    name: str | None = None
    category: str | None = None
    brand: str | None = None
    price_min: Decimal | None = Field(None, ge=0)
    price_max: Decimal | None = Field(None, ge=0)

    @model_validator(mode="after")
    def check_price_range(self) -> Self:
        low, high = self.price_min, self.price_max
        if low is not None and high is not None and low > high:
            raise ValueError("price_min must be less than or equal to price_max")
        return self


class ProductOut(BaseModel):
    # from_attributes=True lets Pydantic read values from an ORM object's attributes.
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    category: str
    brand: str
    price: Decimal  # serialized as a JSON string ("9.99"): exact, no float rounding
    created_at: datetime


class ProductPage(BaseModel):
    items: list[ProductOut]
    total: int  # exact number of rows matching the filters
    page: int
    page_size: int
