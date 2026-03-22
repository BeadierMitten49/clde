from typing import Protocol


class ResolveChannelServiceErrors(Protocol):
    class ChannelNotFoundError(Exception): ...
    class AccessDeniedError(Exception): ...


class ResolveChannelService(ResolveChannelServiceErrors, Protocol):

    async def resolve(
        self,
        session_string: str,
        link: str,
    ) -> tuple[int, str]: ...
