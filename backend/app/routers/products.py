"""HTTP layer for products: parse + validate the request, call the service, return JSON."""

from typing import Annotated

from fastapi import APIRouter, Depends, Query

from app.schemas.products import ProductListQuery, ProductPage
from app.services.products import ProductService, get_product_service

router = APIRouter(prefix="/products", tags=["products"])


@router.get("", response_model=ProductPage)
def list_products(
    # Query() on a Pydantic model = "read every field of this model from the query string".
    query: Annotated[ProductListQuery, Query()],
    service: ProductService = Depends(get_product_service),
) -> ProductPage:
    return service.list_products(query)
