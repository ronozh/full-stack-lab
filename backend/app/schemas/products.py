"""Pydantic schemas for products: the API's CONTRACT (inputs and outputs).

SQLAlchemy models (app/models.py) describe how data is STORED; these schemas describe
what goes over HTTP. Keeping them separate means we can change one without the other.
"""

from datetime import datetime
from decimal import Decimal
from typing import Literal, Self

from pydantic import BaseModel, ConfigDict, Field, model_validator

from app.schemas.common import FilterText, OffsetPage, OffsetPageQuery, check_range

# The sort WHITELIST. A Literal type makes FastAPI reject anything else with a 422,
# so user input can never pick an arbitrary column (or inject SQL) via sort_by.
ProductSortField = Literal["id", "name", "category", "brand", "price", "created_at"]


class ProductListQuery(OffsetPageQuery):
    """Query-string parameters of GET /api/products, validated as one object.

    page, page_size and sort_order are inherited from OffsetPageQuery.
    """

    sort_by: ProductSortField = "id"
    # Filters (all optional)
    name: FilterText | None = None
    category: FilterText | None = None
    brand: FilterText | None = None
    price_min: Decimal | None = Field(None, ge=0)
    price_max: Decimal | None = Field(None, ge=0)

    @model_validator(mode="after")
    def check_price_range(self) -> Self:
        check_range(self.price_min, self.price_max, "price_min", "price_max")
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


ProductPage = OffsetPage[ProductOut]
