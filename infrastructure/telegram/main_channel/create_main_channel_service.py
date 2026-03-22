import asyncio

from telethon import TelegramClient
from telethon.tl.functions.channels import CreateChannelRequest, UpdateUsernameRequest, DeleteChannelRequest
from telethon.tl.functions.messages import ExportChatInviteRequest
from telethon.errors import UsernameOccupiedError, UsernameInvalidError

from infrastructure.telegram.client_config import TelegramClientConfig
from infrastructure.telegram.client_factory import create_client


class TelethonCreateMainChannelService:

    class UsernameInvalidError(Exception): ...

    def __init__(self, config: TelegramClientConfig):
        self._config = config

    async def create(
        self,
        session_string: str,
        title: str,
        username: str,
    ) -> tuple[int, str, str]:
        client = create_client(session_string, self._config)
        await client.connect()
        try:
            result = await client(CreateChannelRequest(
                title=title,
                about="",
                megagroup=False,
            ))
            channel = result.chats[0]
            tg_channel_id = channel.id

            final_username = await self._set_username(client, channel, username)

            invite = await client(ExportChatInviteRequest(
                peer=channel,
                title="main",
                request_needed=False,
            ))

            return tg_channel_id, final_username, invite.link
        finally:
            await client.disconnect()

    async def _set_username(self, client: TelegramClient, channel, username: str) -> str:
        base = username
        attempt = username
        counter = 2

        while True:
            try:
                await client(UpdateUsernameRequest(channel, attempt))
                return attempt
            except UsernameOccupiedError:
                attempt = f"{base}{counter}"
                counter += 1
            except UsernameInvalidError:
                attempt = f"{base}{counter}"
                counter += 1
                await asyncio.sleep(1)
            except Exception:
                await client(DeleteChannelRequest(channel))
                raise self.UsernameInvalidError(f"@{username} не удалось установить username")
