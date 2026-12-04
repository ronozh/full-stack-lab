from fastapi import Depends
from sqlalchemy.orm import Session

from app.db import get_db
from app.pagination import Cursor, encode_cursor, to_cursor_value
from app.repositories import transactions as repository
from app.schemas.common import KeysetPage
from app.schemas.transactions import TransactionListQuery, TransactionOut


class TransactionService:
    def __init__(self, session: Session):
        self.session = session

    def list_transactions(self, query: TransactionListQuery) -> KeysetPage[TransactionOut]:
        page = repository.list_transactions(self.session, query)
        total, is_capped = repository.count_capped(self.session, query)

        def cursor_for(row) -> str:
            value = to_cursor_value(getattr(row, query.sort_by))
            return encode_cursor(Cursor(sort_by=query.sort_by, value=value, id=row.id))

        rows = page.rows
        return KeysetPage[TransactionOut](
            items=[TransactionOut.model_validate(row) for row in rows],
            # next page starts after the LAST row shown; previous page ends before the FIRST
            next_cursor=cursor_for(rows[-1]) if rows and page.has_next else None,
            prev_cursor=cursor_for(rows[0]) if rows and page.has_prev else None,
            total_capped=total,
            is_capped=is_capped,
        )


def get_transaction_service(db: Session = Depends(get_db)) -> TransactionService:
    return TransactionService(db)
