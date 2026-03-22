from domain.repositories.account_repository import AccountRepository
from domain.repositories.server_session_repository import ServerSessionRepository
from domain.services.session_repository import SessionRepository
from domain.services.login_service.import_server_session_service import ImportServerSessionService


class ImportServerSession:

    class SessionPasswordNeededError(Exception): ...

    def __init__(
        self,
        account_repository: AccountRepository,
        session_repository: SessionRepository,
        server_session_repository: ServerSessionRepository,
        import_server_session_service: ImportServerSessionService,
    ):
        self._account_repository = account_repository
        self._session_repository = session_repository
        self._server_session_repository = server_session_repository
        self._service = import_server_session_service

    async def start(self, account_id: int) -> str:
        account = self._account_repository.get_by_id(account_id)
        if account is None:
            raise ValueError(f"Аккаунт {account_id} не найден")

        session_string = self._session_repository.get(account_id)
        if session_string is None:
            raise ValueError(f"Сессия для аккаунта {account_id} не найдена")

        url = await self._service.start()
        return url

    async def confirm(self, account_id: int) -> None:
        session_string = self._session_repository.get(account_id)
        if session_string is None:
            raise ValueError(f"Сессия для аккаунта {account_id} не найдена")

        try:
            await self._service.confirm(authorized_session_string=session_string)
        except self._service.SessionPasswordNeededError:
            raise self.SessionPasswordNeededError()

    async def confirm_2fa(self, account_id: int, password: str) -> None:
        try:
            session_string = await self._service.confirm_2fa(password=password)
        except self._service.WrongPassword:
            raise ValueError("Неверный пароль")

        self._server_session_repository.save(account_id, session_string)

    async def finish(self, account_id: int) -> None:
        session_string = await self._service.get_session_string()
        self._server_session_repository.save(account_id, session_string)
