from dataclasses import dataclass


@dataclass
class TelegramClientConfig:
    api_id: int
    api_hash: str
