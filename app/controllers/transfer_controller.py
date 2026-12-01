from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.entities.transfer_entity import TransferRequest, TransferResponse
from app.services.account_not_found_error import AccountNotFoundError
from app.services.insufficient_funds_error import InsufficientFundsError
from app.services.same_account_transfer_error import SameAccountTransferError
from app.services.transfer_service import TransferService

router = APIRouter(tags=["transfers"])


@router.post("/transfers", response_model=TransferResponse, status_code=status.HTTP_201_CREATED)
def transfer(request: TransferRequest, session: Session = Depends(get_db)) -> TransferResponse:
    try:
        return TransferService(session).transfer(
            request.source_account_id, request.destination_account_id, request.amount_paise
        )
    except AccountNotFoundError:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Account not found")
    except InsufficientFundsError:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Insufficient funds")
    except SameAccountTransferError:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Source and destination accounts must differ",
        )
