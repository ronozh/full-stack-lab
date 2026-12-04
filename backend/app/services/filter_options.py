from fastapi import Depends
from sqlalchemy.orm import Session

from app.db import get_db
from app.models import STATUSES, TIERS
from app.repositories import filter_options as repository
from app.schemas.filter_options import FilterOptions


class FilterOptionsService:
    def __init__(self, session: Session):
        self.session = session

    def get_options(self) -> FilterOptions:
        return FilterOptions(
            tiers=list(TIERS),  # fixed lists come from code ...
            statuses=list(STATUSES),
            categories=repository.list_categories(self.session),  # ... the rest from data
            brands=repository.list_brands(self.session),
            countries=repository.list_countries(self.session),
        )


def get_filter_options_service(db: Session = Depends(get_db)) -> FilterOptionsService:
    return FilterOptionsService(db)
