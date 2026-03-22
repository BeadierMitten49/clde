from typing import Dict, Generic, List, Optional, TypeVar

from domain.models.base import BaseEntity
from domain.repositories.base import BaseRepository

T = TypeVar("T", bound=BaseEntity)


class InMemoryBaseRepository(BaseRepository[T], Generic[T]):

    def __init__(self):
        self._storage: Dict[int, T] = {}
        self._next_id: int = 1

    def get_by_id(self, id: int) -> Optional[T]:
        return self._storage.get(id)

    def get_all(self) -> List[T]:
        return list(self._storage.values())

    def save(self, entity: T) -> T:
        if entity.id is None:
            entity.id = self._next_id
            self._next_id += 1
        self._storage[entity.id] = entity
        return entity

    def delete(self, id: int) -> None:
        self._storage.pop(id, None)
