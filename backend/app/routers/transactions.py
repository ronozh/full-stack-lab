from typing import Annotated

from fastapi import APIRouter, Depends, Query

from app.schemas.common import KeysetPage
from app.schemas.transactions import TransactionListQuery, TransactionOut
from app.services.transactions import TransactionService, get_transaction_service

router = APIRouter(prefix="/transactions", tags=["transactions"])


@router.get("", response_model=KeysetPage[TransactionOut])
def list_transactions(
    query: Annotated[TransactionListQuery, Query()],
    service: TransactionService = Depends(get_transaction_service),
) -> KeysetPage[TransactionOut]:
    return service.list_transactions(query)
