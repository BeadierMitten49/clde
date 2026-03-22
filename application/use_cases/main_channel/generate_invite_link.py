from domain.repositories.channel_repository import ChannelRepository
from domain.repositories.main_channel_repository import MainChannelRepository
from domain.services.session_repository import SessionRepository
from domain.services.main_channel_services.invite_link_service import InviteLinkService
from infrastructure.db.repositories.channel_invite_link_repository import ChannelInviteLinkRepository


class GenerateInviteLink:

    def __init__(
        self,
        channel_repository: ChannelRepository,
        main_channel_repository: MainChannelRepository,
        session_repository: SessionRepository,
        invite_link_service: InviteLinkService,
        invite_link_repository: ChannelInviteLinkRepository,
    ):
        self._channel_repository = channel_repository
        self._main_channel_repository = main_channel_repository
        self._session_repository = session_repository
        self._invite_link_service = invite_link_service
        self._invite_link_repository = invite_link_repository

    async def execute(self, channel_id: int, main_channel_id: int) -> str:
        channel = self._channel_repository.get_by_id(channel_id)
        if channel is None:
            raise ValueError(f"Канал {channel_id} не найден")

        main_channel = self._main_channel_repository.get_by_id(main_channel_id)
        if main_channel is None:
            raise ValueError(f"Основной канал {main_channel_id} не найден")

        session_string = self._session_repository.get(main_channel.account_id)
        if session_string is None:
            raise ValueError(f"Сессия для аккаунта {main_channel.account_id} не найдена")

        existing = self._invite_link_repository.get_by_channel_id(channel_id)
        if existing:
            try:
                await self._invite_link_service.revoke_invite_link(
                    session_string=session_string,
                    main_tg_channel_id=main_channel.tg_channel_id,
                    link=existing.link,
                )
            except Exception:
                pass

        link = await self._invite_link_service.generate_invite_link(
            session_string=session_string,
            main_tg_channel_id=main_channel.tg_channel_id,
            channel_tg_id=channel.tg_channel_id,
        )

        self._invite_link_repository.save(
            channel_id=channel_id,
            main_channel_id=main_channel_id,
            link=link,
        )

        return link
