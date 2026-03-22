from domain.repositories.model_repository import ModelRepository


class DeleteModel:

    def __init__(self, model_repository: ModelRepository):
        self._model_repository = model_repository

    def execute(self, model_id: int) -> None:
        model = self._model_repository.get_by_id(model_id)
        if model is None:
            raise ValueError(f"Модель {model_id} не найдена")
        self._model_repository.delete(model_id)
