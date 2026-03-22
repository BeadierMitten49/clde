from typing import Dict

from domain.services.session_repository import SessionRepository


class InMemorySessionRepository(SessionRepository):

    def __init__(self):
        self._storage: Dict[int, str] = {}

    def save(self, account_id: int, session_string: str) -> None:
        self._storage[account_id] = session_string

    def get(self, account_id: int) -> str | None:
        return self._storage.get(account_id)

    def delete(self, account_id: int) -> None:
        self._storage.pop(account_id, None)
