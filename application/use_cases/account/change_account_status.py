from domain.models.account import Account, AccountStatus
from domain.repositories.account_repository import AccountRepository


class ChangeAccountStatus:

    def __init__(self, account_repository: AccountRepository):
        self._account_repository = account_repository

    def execute(self, account_id: int, status: AccountStatus) -> Account:
        account = self._account_repository.get_by_id(account_id)
        if account is None:
            raise ValueError(f"Аккаунт {account_id} не найден")
        account.status = status
        return self._account_repository.save(account)
