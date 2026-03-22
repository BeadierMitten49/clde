from typing import Protocol

from domain.exceptions.phone_login_service import PhoneLoginServiceErrors


class PhoneLoginService(PhoneLoginServiceErrors, Protocol):

    async def send_code(self, phone: str) -> None: ...

    async def confirm_code(self, phone: str, code: str) -> str: ...

    async def confirm_2fa(self, password: str) -> str: ...
