from fastapi import Depends
from sqlalchemy.orm import Session

from app.db import get_db
from app.repositories import users as repository
from app.schemas.common import OffsetPage
from app.schemas.users import UserListQuery, UserOut


class UserService:
    def __init__(self, session: Session):
        self.session = session

    def list_users(self, query: UserListQuery) -> OffsetPage[UserOut]:
        rows, total = repository.list_users(self.session, query)
        return OffsetPage[UserOut](
            items=[UserOut.model_validate(row) for row in rows],
            total=total,
            page=query.page,
            page_size=query.page_size,
        )


def get_user_service(db: Session = Depends(get_db)) -> UserService:
    return UserService(db)
