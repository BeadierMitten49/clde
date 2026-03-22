from abc import ABC, abstractmethod


class SessionRepository(ABC):

    @abstractmethod
    def save(self, account_id: int, session_string: str) -> None:
        raise NotImplementedError

    @abstractmethod
    def get(self, account_id: int) -> str | None:
        raise NotImplementedError

    @abstractmethod
    def delete(self, account_id: int) -> None:
        raise NotImplementedError
