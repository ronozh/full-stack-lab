from fastapi import APIRouter, Depends

from app.schemas.filter_options import FilterOptions
from app.services.filter_options import FilterOptionsService, get_filter_options_service

router = APIRouter(tags=["filter options"])


@router.get("/filter-options", response_model=FilterOptions)
def get_filter_options(
    service: FilterOptionsService = Depends(get_filter_options_service),
) -> FilterOptions:
    return service.get_options()
