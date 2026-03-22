from abc import abstractmethod
from typing import List

from ..models.account import Account, AccountStatus
from .base import BaseRepository


class AccountRepository(BaseRepository[Account]):

    @abstractmethod
    def get_by_status(self, status: AccountStatus) -> List[Account]:
        raise NotImplementedError

    @abstractmethod
    def get_by_phone(self, phone: str) -> Account | None:
        raise NotImplementedError
