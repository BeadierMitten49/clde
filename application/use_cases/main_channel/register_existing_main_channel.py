from domain.models.main_channel import MainChannel, MainChannelStatus
from domain.repositories.main_channel_repository import MainChannelRepository
from domain.services.session_repository import SessionRepository
from domain.services.main_channel_services.resolve_main_channel_service import ResolveMainChannelService


class RegisterExistingMainChannel:

    def __init__(
        self,
        main_channel_repository: MainChannelRepository,
        session_repository: SessionRepository,
        resolve_main_channel_service: ResolveMainChannelService,
    ):
        self._main_channel_repository = main_channel_repository
        self._session_repository = session_repository
        self._resolve_main_channel_service = resolve_main_channel_service

    async def execute(self, link: str, account_id: int) -> MainChannel:
        session_string = self._session_repository.get(account_id)
        if session_string is None:
            raise ValueError(f"Сессия для аккаунта {account_id} не найдена")

        tg_channel_id, display_name, current_link = await self._resolve_main_channel_service.resolve(
            session_string=session_string,
            link=link,
        )

        main_channel = MainChannel(
            tg_channel_id=tg_channel_id,
            username=display_name,
            status=MainChannelStatus.ACTIVE,
            account_id=account_id,
            current_link=current_link,
        )
        return self._main_channel_repository.save(main_channel)
