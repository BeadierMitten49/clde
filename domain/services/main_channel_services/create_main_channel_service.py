from typing import Protocol


class CreateMainChannelServiceErrors(Protocol):
    class UsernameInvalidError(Exception): ...


class CreateMainChannelService(CreateMainChannelServiceErrors, Protocol):

    async def create(
        self,
        session_string: str,
        title: str,
        username: str,
    ) -> tuple[int, str, str]: ...
