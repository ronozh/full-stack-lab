"""Service = the use case ("list products"), between the HTTP router and the repository.

It is thin today (call the repository, convert ORM rows to schemas), but it is the place
where business rules go as the app grows, and it is easy to replace with a fake in tests.
"""

from fastapi import Depends
from sqlalchemy.orm import Session

from app.db import get_db
from app.repositories import products as repository
from app.schemas.products import ProductListQuery, ProductOut, ProductPage


class ProductService:
    def __init__(self, session: Session):
        self.session = session

    def list_products(self, query: ProductListQuery) -> ProductPage:
        rows, total = repository.list_products(self.session, query)
        return ProductPage(
            items=[ProductOut.model_validate(row) for row in rows],
            total=total,
            page=query.page,
            page_size=query.page_size,
        )


def get_product_service(db: Session = Depends(get_db)) -> ProductService:
    """FastAPI dependency: builds the service with a per-request database session."""
    return ProductService(db)
