import io
from typing import Protocol


class CreateChannelServiceErrors(Protocol):
    class UsernameInvalidError(Exception): ...


class CreateChannelService(CreateChannelServiceErrors, Protocol):

    async def create(
        self,
        session_string: str,
        title: str,
        username: str,
        photo_bytes: io.BytesIO | None = None,
    ) -> tuple[int, str]: ...
