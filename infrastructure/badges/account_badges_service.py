from dataclasses import dataclass
from typing import Callable

from domain.repositories.badges_main_channel_repository import BadgesMainChannelRepository
from domain.repositories.server_session_repository import ServerSessionRepository


@dataclass
class Badge:
    id: str
    label: str
    check: Callable[[int], bool]


class AccountBadgesService:
    def __init__(
        self,
        server_session_repository: ServerSessionRepository,
        main_channel_repository: BadgesMainChannelRepository,
    ):
        self._server_session_repository = server_session_repository
        self._main_channel_repository = main_channel_repository

        self._badges: list[Badge] = [
            Badge(
                id="server_session",
                label="Сервер",
                check=lambda aid: self._server_session_repository.get(aid) is not None,
            ),
            Badge(
                id="has_main_channel",
                label="Осн. канал",
                check=lambda aid: bool(self._main_channel_repository.get_by_account_id(aid)),
            ),
        ]

    def get_badges(self, account_id: int) -> list[dict]:
        return [
            {"id": b.id, "label": b.label}
            for b in self._badges
            if b.check(account_id)
        ]
