from typing import List

from domain.models.channel import Channel, ChannelStatus
from domain.repositories.channel_repository import ChannelRepository
from infrastructure.stub.base import InMemoryBaseRepository


class InMemoryChannelRepository(InMemoryBaseRepository[Channel], ChannelRepository):

    def get_by_status(self, status: ChannelStatus) -> List[Channel]:
        return [c for c in self._storage.values() if c.status == status]

    def get_by_account_id(self, account_id: int) -> List[Channel]:
        return [c for c in self._storage.values() if c.account_id == account_id]

    def get_by_model_id(self, model_id: int) -> List[Channel]:
        return [c for c in self._storage.values() if c.model_id == model_id]

    def get_by_main_channel_id(self, main_channel_id: int) -> List[Channel]:
        return [c for c in self._storage.values() if c.main_channel_id == main_channel_id]

    def count_by_account_id(self, account_id: int) -> int:
        return len(self.get_by_account_id(account_id))
