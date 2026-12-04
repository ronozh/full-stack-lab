from typing import Annotated

from fastapi import APIRouter, Depends, Query

from app.schemas.common import OffsetPage
from app.schemas.users import UserListQuery, UserOut
from app.services.users import UserService, get_user_service

router = APIRouter(prefix="/users", tags=["users"])


@router.get("", response_model=OffsetPage[UserOut])
def list_users(
    query: Annotated[UserListQuery, Query()],
    service: UserService = Depends(get_user_service),
) -> OffsetPage[UserOut]:
    return service.list_users(query)
