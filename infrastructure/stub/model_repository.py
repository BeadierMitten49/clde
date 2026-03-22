from typing import List

from domain.models.model import Model
from domain.repositories.model_repository import ModelRepository
from infrastructure.stub.base import InMemoryBaseRepository


class InMemoryModelRepository(InMemoryBaseRepository[Model], ModelRepository):

    def get_by_name(self, name: str) -> Model | None:
        return next((m for m in self._storage.values() if m.name == name), None)

    def search_by_tag(self, tag: str) -> List[Model]:
        return [m for m in self._storage.values() if tag in m.tags]
