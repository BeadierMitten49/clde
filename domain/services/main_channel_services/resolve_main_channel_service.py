from typing import Protocol


class ResolveMainChannelServiceErrors(Protocol):
    class ChannelNotFoundError(Exception): ...
    class AccessDeniedError(Exception): ...


class ResolveMainChannelService(ResolveMainChannelServiceErrors, Protocol):

    async def resolve(
        self,
        session_string: str,
        link: str,
    ) -> tuple[int, str, str]: ...
