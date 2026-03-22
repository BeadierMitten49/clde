from typing import Protocol


class InviteLinkService(Protocol):
    async def generate_invite_link(
        self,
        session_string: str,
        main_tg_channel_id: int,
        channel_tg_id: int,
    ) -> str: ...

    async def revoke_invite_link(
        self,
        session_string: str,
        main_tg_channel_id: int,
        link: str,
    ) -> None: ...
