from domain.repositories.settings_repository import SettingsRepository

CATEGORY = "telegram"


class TelegramSettings:

    def __init__(self, repository: SettingsRepository):
        self._repository = repository

    def get_api_id(self) -> int | None:
        value = self._repository.get("api_id", CATEGORY)
        return int(value) if value else None

    def set_api_id(self, value: int) -> None:
        self._repository.set("api_id", str(value), CATEGORY)

    def get_api_hash(self) -> str | None:
        return self._repository.get("api_hash", CATEGORY)

    def set_api_hash(self, value: str) -> None:
        self._repository.set("api_hash", value, CATEGORY)

    def get_config(self):
        from infrastructure.telegram.client_config import TelegramClientConfig
        api_id = self.get_api_id()
        api_hash = self.get_api_hash()
        if not api_id or not api_hash:
            raise ValueError("Telegram API не настроен. Укажите api_id и api_hash в настройках.")
        return TelegramClientConfig(api_id=api_id, api_hash=api_hash)
