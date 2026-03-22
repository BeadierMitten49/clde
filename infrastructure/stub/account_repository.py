from typing import List

from domain.models.account import Account, AccountStatus
from domain.repositories.account_repository import AccountRepository
from infrastructure.stub.base import InMemoryBaseRepository


class InMemoryAccountRepository(InMemoryBaseRepository[Account], AccountRepository):

    def get_by_status(self, status: AccountStatus) -> List[Account]:
        return [a for a in self._storage.values() if a.status == status]

    def get_by_phone(self, phone: str) -> Account | None:
        return next((a for a in self._storage.values() if a.phone == phone), None)
