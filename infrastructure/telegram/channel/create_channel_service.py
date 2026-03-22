import io
import asyncio

from telethon import TelegramClient
from telethon.tl.functions.channels import CreateChannelRequest, UpdateUsernameRequest, DeleteChannelRequest, EditPhotoRequest
from telethon.tl.types import InputChatUploadedPhoto
from telethon.errors import UsernameOccupiedError, UsernameInvalidError

from infrastructure.telegram.client_config import TelegramClientConfig
from infrastructure.telegram.client_factory import create_client


class TelethonCreateChannelService:

    class UsernameInvalidError(Exception): ...

    def __init__(self, config: TelegramClientConfig):
        self._config = config

    async def create(
        self,
        session_string: str,
        title: str,
        username: str,
        photo_bytes: io.BytesIO | None = None,
    ) -> tuple[int, str]:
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

            if photo_bytes:
                await self._set_photo(client, channel, photo_bytes)

            return tg_channel_id, final_username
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

    async def _set_photo(self, client: TelegramClient, channel, photo_bytes: io.BytesIO) -> None:
        file = await client.upload_file(photo_bytes, file_name="photo.jpg")
        await client(EditPhotoRequest(channel, InputChatUploadedPhoto(file)))
