from datetime import datetime, UTC

from domain.models.main_channel import MainChannel, MainChannelStatus
from domain.repositories.main_channel_repository import MainChannelRepository
from domain.services.session_repository import SessionRepository
from domain.services.main_channel_services.create_main_channel_service import CreateMainChannelService


class CreateMainChannel:

    def __init__(
        self,
        main_channel_repository: MainChannelRepository,
        session_repository: SessionRepository,
        create_main_channel_service: CreateMainChannelService,
    ):
        self._main_channel_repository = main_channel_repository
        self._session_repository = session_repository
        self._create_main_channel_service = create_main_channel_service

    async def execute(
        self,
        account_id: int,
        title: str,
        username: str,
    ) -> MainChannel:
        session_string = self._session_repository.get(account_id)
        if session_string is None:
            raise ValueError(f"Сессия для аккаунта {account_id} не найдена")

        tg_channel_id, final_username, invite_link = await self._create_main_channel_service.create(
            session_string=session_string,
            title=title,
            username=username,
        )

        main_channel = MainChannel(
            tg_channel_id=tg_channel_id,
            username=final_username,
            status=MainChannelStatus.ACTIVE,
            account_id=account_id,
            current_link=invite_link,
        )
        return self._main_channel_repository.save(main_channel)
