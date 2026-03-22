from abc import abstractmethod
from typing import List

from ..models.main_channel import MainChannel, MainChannelStatus
from .base import BaseRepository


class MainChannelRepository(BaseRepository[MainChannel]):

    @abstractmethod
    def get_by_status(self, status: MainChannelStatus) -> List[MainChannel]:
        raise NotImplementedError

    @abstractmethod
    def get_active(self) -> List[MainChannel]:
        raise NotImplementedError
