from domain.models.account import Account, AccountStatus
from domain.repositories.account_repository import AccountRepository
from domain.services.login_service.phone_login_service import PhoneLoginService
from domain.services.session_repository import SessionRepository


class ImportAccountPhone:

    def __init__(
        self,
        phone_login_service: PhoneLoginService,
        account_repository: AccountRepository,
        session_repository: SessionRepository,
    ):
        self._phone_login_service = phone_login_service
        self._account_repository = account_repository
        self._session_repository = session_repository

    async def send_code(self, phone: str) -> None:
        await self._phone_login_service.send_code(phone)

    async def confirm_code(self, phone: str, code: str) -> Account:
        session_string = await self._phone_login_service.confirm_code(phone, code)
        return await self._save_account(phone, session_string)

    async def confirm_2fa(self, phone: str, password: str) -> Account:
        session_string = await self._phone_login_service.confirm_2fa(password)
        return await self._save_account(phone, session_string)

    async def _save_account(self, phone: str, session_string: str) -> Account:
        account = Account(phone=phone, status=AccountStatus.ACTIVE)
        account = self._account_repository.save(account)
        self._session_repository.save(account.id, session_string)
        return account
