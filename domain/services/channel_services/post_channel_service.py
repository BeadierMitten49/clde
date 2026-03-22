import io
from typing import Protocol


class PostChannelServiceErrors(Protocol):
    class SendError(Exception): ...


class PostChannelService(PostChannelServiceErrors, Protocol):

    async def send(
        self,
        session_string: str,
        tg_channel_id: int,
        text: str,
        media: list[io.BytesIO] | None = None,
    ) -> None: ...
