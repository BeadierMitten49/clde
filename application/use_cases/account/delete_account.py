from domain.repositories.account_repository import AccountRepository
from domain.services.session_repository import SessionRepository


class DeleteAccount:

    def __init__(
        self,
        account_repository: AccountRepository,
        session_repository: SessionRepository,
    ):
        self._account_repository = account_repository
        self._session_repository = session_repository

    def execute(self, account_id: int) -> None:
        account = self._account_repository.get_by_id(account_id)
        if account is None:
            raise ValueError(f"Аккаунт {account_id} не найден")
        self._session_repository.delete(account_id)
        self._account_repository.delete(account_id)