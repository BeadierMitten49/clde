from domain.models.model import Model
from domain.repositories.model_repository import ModelRepository


class CreateModel:

    def __init__(self, model_repository: ModelRepository):
        self._model_repository = model_repository

    def execute(self, name: str, username_variants: list[str], tags: list[str]) -> Model:
        existing = self._model_repository.get_by_name(name)
        if existing is not None:
            raise ValueError(f"Модель с именем '{name}' уже существует")
        model = Model(name=name, username_variants=username_variants, tags=tags)
        return self._model_repository.save(model)
