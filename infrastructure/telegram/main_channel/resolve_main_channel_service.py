from telethon.tl.types import Channel
from telethon.errors import UsernameNotOccupiedError, UsernameInvalidError, ChannelPrivateError

from infrastructure.telegram.client_config import TelegramClientConfig
from infrastructure.telegram.client_factory import create_client


class TelethonResolveMainChannelService:

    class ChannelNotFoundError(Exception): ...
    class AccessDeniedError(Exception): ...

    def __init__(self, config: TelegramClientConfig):
        self._config = config

    async def resolve(
        self,
        session_string: str,
        link: str,
    ) -> tuple[int, str, str]:
        """Returns (tg_channel_id, display_name, current_link)"""
        client = create_client(session_string, self._config)
        await client.connect()
        try:
            entity = await client.get_entity(link)

            if not isinstance(entity, Channel):
                raise self.ChannelNotFoundError(f"'{link}' не является каналом")

            if entity.username:
                display_name = entity.username
                current_link = f"https://t.me/{entity.username}"
            else:
                display_name = entity.title
                current_link = link

            return entity.id, display_name, current_link
        except (UsernameNotOccupiedError, UsernameInvalidError):
            raise self.ChannelNotFoundError(f"Канал '{link}' не найден")
        except ChannelPrivateError:
            raise self.AccessDeniedError(f"Нет доступа к каналу '{link}'")
        finally:
            await client.disconnect()
