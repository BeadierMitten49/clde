from typing import List

from domain.models.main_channel import MainChannel, MainChannelStatus
from domain.repositories.main_channel_repository import MainChannelRepository
from infrastructure.stub.base import InMemoryBaseRepository


class InMemoryMainChannelRepository(InMemoryBaseRepository[MainChannel], MainChannelRepository):

    def get_by_status(self, status: MainChannelStatus) -> List[MainChannel]:
        return [mc for mc in self._storage.values() if mc.status == status]

    def get_active(self) -> List[MainChannel]:
        return self.get_by_status(MainChannelStatus.ACTIVE)
