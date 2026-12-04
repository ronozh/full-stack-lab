from pydantic import BaseModel


class FilterOptions(BaseModel):
    """Values for the dropdowns in the frontend's filter popover."""

    tiers: list[str]
    categories: list[str]
    brands: list[str]
    countries: list[str]
    statuses: list[str]
