from dataclasses import asdict

from telethon import TelegramClient
from telethon.errors import (
    PhoneNumberInvalidError as TelethonPhoneNumberInvalidError,
    PhoneCodeInvalidError,
    PhoneCodeExpiredError,
    SessionPasswordNeededError as TelethonSessionPasswordNeededError,
    PasswordHashInvalidError,
)
from telethon.sessions import StringSession

from infrastructure.telegram.client_config import TelegramClientConfig


class TelethonPhoneLoginService:

    class PhoneNumberInvalidError(Exception): ...
    class CodeInvalid(Exception): ...
    class SessionPasswordNeededError(Exception): ...
    class WrongPassword(Exception): ...

    def __init__(self, config: TelegramClientConfig):
        self._config = config
        self._client: TelegramClient | None = None
        self._phone: str | None = None

    async def send_code(self, phone: str) -> None:
        await self._cleanup()
        self._client = TelegramClient(StringSession(), **asdict(self._config))
        await self._client.connect()
        try:
            await self._client.send_code_request(phone)
        except TelethonPhoneNumberInvalidError:
            await self._cleanup()
            raise self.PhoneNumberInvalidError(f"Номер {phone} недействителен")
        self._phone = phone

    async def confirm_code(self, phone: str, code: str) -> str:
        try:
            await self._client.sign_in(phone=self._phone, code=code)
        except (PhoneCodeInvalidError, PhoneCodeExpiredError):
            raise self.CodeInvalid("Неверный или истёкший код")
        except TelethonSessionPasswordNeededError:
            raise self.SessionPasswordNeededError()
        session_string = self._client.session.save()
        await self._cleanup()
        return session_string

    async def confirm_2fa(self, password: str) -> str:
        try:
            await self._client.sign_in(password=password)
        except PasswordHashInvalidError:
            raise self.WrongPassword("Неверный пароль 2FA")
        session_string = self._client.session.save()
        await self._cleanup()
        return session_string

    async def _cleanup(self) -> None:
        if self._client:
            await self._client.disconnect()
            self._client = None
            self._phone = None