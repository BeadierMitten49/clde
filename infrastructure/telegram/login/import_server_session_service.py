import asyncio
from dataclasses import asdict

from telethon import TelegramClient
from telethon.sessions import StringSession
from telethon.tl import functions
from telethon.errors import SessionPasswordNeededError, PasswordHashInvalidError

from infrastructure.telegram.client_config import TelegramClientConfig
from infrastructure.telegram.client_factory import create_client


class TelethonImportServerSessionService:

    class SessionExpiredError(Exception): ...
    class SessionPasswordNeededError(Exception): ...
    class WrongPassword(Exception): ...

    def __init__(self, config: TelegramClientConfig):
        self._config = config
        self._new_client: TelegramClient | None = None
        self._qr_login = None
        self._wait_task = None

    async def start(self) -> str:
        self._new_client = TelegramClient(StringSession(), **asdict(self._config))
        await self._new_client.connect()

        self._qr_login = await self._new_client.qr_login()
        self._wait_task = asyncio.create_task(self._qr_login.wait())

        return self._qr_login.url

    async def confirm(self, authorized_session_string: str) -> None:
        if self._new_client is None or self._qr_login is None:
            raise self.SessionExpiredError("QR сессия не найдена — начните заново")

        authorized_client = create_client(authorized_session_string, self._config)
        await authorized_client.connect()
        try:
            await authorized_client(functions.auth.AcceptLoginTokenRequest(
                token=self._qr_login.token,
            ))
        finally:
            await authorized_client.disconnect()

        try:
            await self._wait_task
        except SessionPasswordNeededError:
            raise self.SessionPasswordNeededError()

    async def get_session_string(self) -> str:
        if self._new_client is None:
            raise self.SessionExpiredError("QR сессия не найдена — начните заново")

        session_string = self._new_client.session.save()
        await self._cleanup()
        return session_string

    async def confirm_2fa(self, password: str) -> str:
        if self._new_client is None:
            raise self.SessionExpiredError("QR сессия не найдена — начните заново")

        try:
            await self._new_client.sign_in(password=password)
        except PasswordHashInvalidError:
            raise self.WrongPassword("Неверный пароль")

        session_string = self._new_client.session.save()
        await self._cleanup()
        return session_string

    async def _cleanup(self) -> None:
        if self._new_client:
            await self._new_client.disconnect()
            self._new_client = None
        self._qr_login = None
        self._wait_task = None
