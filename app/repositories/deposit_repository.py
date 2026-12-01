from app.schema import WalletDeposit


class DepositRepository:
    def __init__(self, session):
        self.session = session

    def create(self, account_id, amount_paise: int) -> WalletDeposit:
        deposit = WalletDeposit(account_id=account_id, amount_paise=amount_paise)
        self.session.add(deposit)
        return deposit
