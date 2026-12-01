from fastapi import FastAPI

from app.controllers.create_account_controller import router as create_account_router
from app.controllers.deposit_controller import router as deposit_router
from app.controllers.get_balance_controller import router as get_balance_router
from app.controllers.transfer_controller import router as transfer_router

app = FastAPI(title="Wallet API", version="0.1.0")
app.include_router(create_account_router)
app.include_router(get_balance_router)
app.include_router(deposit_router)
app.include_router(transfer_router)
