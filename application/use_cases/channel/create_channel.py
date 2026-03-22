import io
from datetime import datetime, UTC

from domain.models.channel import Channel, ChannelStatus
from domain.repositories.channel_repository import ChannelRepository
from domain.repositories.main_channel_repository import MainChannelRepository
from domain.services.session_repository import SessionRepository
from domain.services.channel_services.create_channel_service import CreateChannelService
from domain.services.main_channel_services.invite_link_service import InviteLinkService
from infrastructure.db.repositories.channel_invite_link_repository import ChannelInviteLinkRepository


class CreateChannel:

    def __init__(
        self,
        channel_repository: ChannelRepository,
        main_channel_repository: MainChannelRepository,
        session_repository: SessionRepository,
        channel_service: CreateChannelService,
        invite_link_service: InviteLinkService,
        invite_link_repository: ChannelInviteLinkRepository,
    ):
        self._channel_repository = channel_repository
        self._main_channel_repository = main_channel_repository
        self._session_repository = session_repository
        self._channel_service = channel_service
        self._invite_link_service = invite_link_service
        self._invite_link_repository = invite_link_repository

    async def execute(
        self,
        account_id: int,
        model_id: int,
        title: str,
        username: str,
        photo_bytes: io.BytesIO | None = None,
        main_channel_id: int | None = None,
    ) -> Channel:
        session_string = self._session_repository.get(account_id)
        if session_string is None:
            raise ValueError(f"Сессия для аккаунта {account_id} не найдена")

        tg_channel_id, final_username = await self._channel_service.create(
            session_string=session_string,
            title=title,
            username=username,
            photo_bytes=photo_bytes,
        )

        channel = Channel(
            tg_channel_id=tg_channel_id,
            username=final_username,
            account_id=account_id,
            model_id=model_id,
            main_channel_id=main_channel_id,
            status=ChannelStatus.ACTIVE,
            created_at=datetime.now(UTC),
        )
        channel = self._channel_repository.save(channel)

        if main_channel_id:
            await self._generate_invite_link(channel, main_channel_id)

        return channel

    async def _generate_invite_link(self, channel: Channel, main_channel_id: int) -> None:
        main_channel = self._main_channel_repository.get_by_id(main_channel_id)
        if main_channel is None:
            return

        session_string = self._session_repository.get(main_channel.account_id)
        if session_string is None:
            return

        link = await self._invite_link_service.generate_invite_link(
            session_string=session_string,
            main_tg_channel_id=main_channel.tg_channel_id,
            channel_tg_id=channel.tg_channel_id,
        )

        self._invite_link_repository.save(
            channel_id=channel.id,
            main_channel_id=main_channel_id,
            link=link,
        )
