import io

from domain.repositories.channel_repository import ChannelRepository
from domain.services.session_repository import SessionRepository
from domain.services.channel_services.post_channel_service import PostChannelService


class SendPost:

    def __init__(
        self,
        channel_repository: ChannelRepository,
        session_repository: SessionRepository,
        post_channel_service: PostChannelService,
    ):
        self._channel_repository = channel_repository
        self._session_repository = session_repository
        self._post_channel_service = post_channel_service

    async def execute(
        self,
        channel_id: int,
        text: str,
        media: list[io.BytesIO] | None = None,
    ) -> None:
        channel = self._channel_repository.get_by_id(channel_id)
        if channel is None:
            raise ValueError(f"Канал {channel_id} не найден")

        session_string = self._session_repository.get(channel.account_id)
        if session_string is None:
            raise ValueError(f"Сессия для аккаунта {channel.account_id} не найдена")

        await self._post_channel_service.send(
            session_string=session_string,
            tg_channel_id=channel.tg_channel_id,
            text=text,
            media=media,
        )
