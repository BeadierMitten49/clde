from dataclasses import asdict

from telethon import TelegramClient
from telethon.sessions import StringSession

from infrastructure.telegram.client_config import TelegramClientConfig


def create_client(session_string: str, config: TelegramClientConfig) -> TelegramClient:
    return TelegramClient(StringSession(session_string), **asdict(config))
