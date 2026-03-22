from telethon.tl.functions.messages import ExportChatInviteRequest, DeleteExportedChatInviteRequest

from infrastructure.telegram.client_config import TelegramClientConfig
from infrastructure.telegram.client_factory import create_client


class TelethonInviteLinkService:

    def __init__(self, config: TelegramClientConfig):
        self._config = config

    async def generate_invite_link(
        self,
        session_string: str,
        main_tg_channel_id: int,
        channel_tg_id: int,
    ) -> str:
        client = create_client(session_string, self._config)
        await client.connect()
        try:
            peer = int(f"-100{main_tg_channel_id}")
            invite = await client(ExportChatInviteRequest(
                peer=peer,
                title=str(channel_tg_id),
                request_needed=False,
            ))
            return invite.link
        finally:
            await client.disconnect()

    async def revoke_invite_link(
        self,
        session_string: str,
        main_tg_channel_id: int,
        link: str,
    ) -> None:
        client = create_client(session_string, self._config)
        await client.connect()
        try:
            peer = int(f"-100{main_tg_channel_id}")
            await client(DeleteExportedChatInviteRequest(peer=peer, link=link))
        finally:
            await client.disconnect()
