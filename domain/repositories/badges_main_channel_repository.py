from abc import abstractmethod
from typing import List

from domain.models.main_channel import MainChannel
from domain.repositories.main_channel_repository import MainChannelRepository


class BadgesMainChannelRepository(MainChannelRepository):

    @abstractmethod
    def get_by_account_id(self, account_id: int) -> List[MainChannel]:
        raise NotImplementedError
