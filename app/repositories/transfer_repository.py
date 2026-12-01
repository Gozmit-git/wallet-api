from app.schema import WalletTransfer


class TransferRepository:
    def __init__(self, session):
        self.session = session

    def create(self, source_account_id, destination_account_id, amount_paise: int) -> WalletTransfer:
        transfer = WalletTransfer(
            source_account_id=source_account_id,
            destination_account_id=destination_account_id,
            amount_paise=amount_paise,
        )
        self.session.add(transfer)
        self.session.flush()
        return transfer
