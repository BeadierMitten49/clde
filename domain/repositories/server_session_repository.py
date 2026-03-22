from typing import Protocol


class ServerSessionRepository(Protocol):

    def get(self, account_id: int) -> str | None: ...

    def save(self, account_id: int, session_string: str) -> None: ...

    def delete(self, account_id: int) -> None: ...
