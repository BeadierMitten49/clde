import io

from domain.repositories.channel_repository import ChannelRepository
from domain.services.session_repository import SessionRepository
from domain.services.channel_services.post_channel_service import PostChannelService
from infrastructure.db.repositories.channel_invite_link_repository import ChannelInviteLinkRepository
from application.use_cases.post.send_post import SendPost


class SendPostWithTemplate(SendPost):

    def __init__(
        self,
        channel_repository: ChannelRepository,
        session_repository: SessionRepository,
        post_channel_service: PostChannelService,
        invite_link_repository: ChannelInviteLinkRepository,
    ):
        super().__init__(
            channel_repository=channel_repository,
            session_repository=session_repository,
            post_channel_service=post_channel_service,
        )
        self._invite_link_repository = invite_link_repository

    async def execute(
        self,
        channel_id: int,
        text: str,
        media: list[io.BytesIO] | None = None,
    ) -> None:
        rendered = self._render_text(channel_id, text)
        await super().execute(channel_id, rendered, media)

    def _render_text(self, channel_id: int, text: str) -> str:
        invite = self._invite_link_repository.get_by_channel_id(channel_id)
        return text.replace(
            "{main_channel_link}",
            invite.link if invite else "",
        )
