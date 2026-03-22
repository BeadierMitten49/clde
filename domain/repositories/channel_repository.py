from abc import abstractmethod
from typing import List

from ..models.channel import Channel, ChannelStatus
from .base import BaseRepository


class ChannelRepository(BaseRepository[Channel]):

    @abstractmethod
    def get_by_status(self, status: ChannelStatus) -> List[Channel]:
        raise NotImplementedError

    @abstractmethod
    def get_by_account_id(self, account_id: int) -> List[Channel]:
        raise NotImplementedError

    @abstractmethod
    def get_by_model_id(self, model_id: int) -> List[Channel]:
        raise NotImplementedError

    @abstractmethod
    def get_by_main_channel_id(self, main_channel_id: int) -> List[Channel]:
        raise NotImplementedError

    @abstractmethod
    def count_by_account_id(self, account_id: int) -> int:
        raise NotImplementedError
