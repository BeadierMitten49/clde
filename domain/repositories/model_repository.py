from abc import abstractmethod
from typing import List

from ..models.model import Model
from .base import BaseRepository


class ModelRepository(BaseRepository[Model]):

    @abstractmethod
    def get_by_name(self, name: str) -> Model | None:
        raise NotImplementedError

    @abstractmethod
    def search_by_tag(self, tag: str) -> List[Model]:
        raise NotImplementedError
