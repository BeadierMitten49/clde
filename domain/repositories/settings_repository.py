from typing import Protocol


class SettingsRepository(Protocol):

    def get(self, key: str, category: str) -> str | None: ...

    def set(self, key: str, value: str, category: str) -> None: ...

    def get_all(self, category: str) -> dict[str, str]: ...
