import io

from infrastructure.telegram.client_config import TelegramClientConfig
from infrastructure.telegram.client_factory import create_client


class TelethonPostChannelService:

    class SendError(Exception): ...

    def __init__(self, config: TelegramClientConfig):
        self._config = config

    async def send(
        self,
        session_string: str,
        tg_channel_id: int,
        text: str,
        media: list[io.BytesIO] | None = None,
    ) -> None:
        client = create_client(session_string, self._config)
        await client.connect()
        try:
            peer = int(f"-100{tg_channel_id}")
            if media:
                files = []
                for i, m in enumerate(media):
                    uploaded = await client.upload_file(m, file_name=f"media_{i}.jpg")
                    files.append(uploaded)

                if len(files) == 1:
                    await client.send_file(peer, files[0], caption=text)
                else:
                    await client.send_file(peer, files, caption=text)
            else:
                await client.send_message(peer, text)
        except Exception as e:
            raise self.SendError(str(e))
        finally:
            await client.disconnect()
