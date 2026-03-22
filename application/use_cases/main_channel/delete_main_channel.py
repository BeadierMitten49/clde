from domain.repositories.main_channel_repository import MainChannelRepository
from domain.services.session_repository import SessionRepository
from domain.services.main_channel_services.invite_link_service import InviteLinkService
from infrastructure.db.repositories.channel_invite_link_repository import ChannelInviteLinkRepository


class DeleteMainChannel:

    def __init__(
        self,
        main_channel_repository: MainChannelRepository,
        session_repository: SessionRepository,
        invite_link_service: InviteLinkService,
        invite_link_repository: ChannelInviteLinkRepository,
    ):
        self._main_channel_repository = main_channel_repository
        self._session_repository = session_repository
        self._invite_link_service = invite_link_service
        self._invite_link_repository = invite_link_repository

    async def execute(self, main_channel_id: int) -> None:
        main_channel = self._main_channel_repository.get_by_id(main_channel_id)
        if main_channel is None:
            raise ValueError(f"Основной канал {main_channel_id} не найден")

        session_string = self._session_repository.get(main_channel.account_id)

        if session_string:
            invite_links = self._invite_link_repository.get_by_main_channel_id(main_channel_id)
            for invite in invite_links:
                try:
                    await self._invite_link_service.revoke_invite_link(
                        session_string=session_string,
                        main_tg_channel_id=main_channel.tg_channel_id,
                        link=invite.link,
                    )
                except Exception:
                    pass

        self._main_channel_repository.delete(main_channel_id)
