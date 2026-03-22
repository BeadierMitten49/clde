from typing import List

from sqlalchemy.orm import sessionmaker, Session

from domain.models.model import Model
from domain.repositories.model_repository import ModelRepository
from infrastructure.db.models.model import ModelModel


class SQLiteModelRepository(ModelRepository):

    def __init__(self, session_factory: sessionmaker[Session]):
        self._session_factory = session_factory

    def get_by_id(self, id: int) -> Model | None:
        with self._session_factory() as session:
            model = session.get(ModelModel, id)
            return self._to_domain(model) if model else None

    def get_all(self) -> List[Model]:
        with self._session_factory() as session:
            models = session.query(ModelModel).all()
            return [self._to_domain(m) for m in models]

    def get_by_name(self, name: str) -> Model | None:
        with self._session_factory() as session:
            model = session.query(ModelModel).filter(ModelModel.name == name).first()
            return self._to_domain(model) if model else None

    def search_by_tag(self, tag: str) -> List[Model]:
        with self._session_factory() as session:
            models = session.query(ModelModel).filter(ModelModel.tags.contains(tag)).all()
            return [self._to_domain(m) for m in models]

    def save(self, entity: Model) -> Model:
        with self._session_factory() as session:
            if entity.id is None:
                model = self._to_db_model(entity)
                session.add(model)
                session.flush()
                entity.id = model.id
            else:
                model = session.get(ModelModel, entity.id)
                model.name = entity.name
                model.username_variants = entity.username_variants
                model.tags = entity.tags
            session.commit()
            return entity

    def delete(self, id: int) -> None:
        with self._session_factory() as session:
            model = session.get(ModelModel, id)
            if model:
                session.delete(model)
                session.commit()

    def _to_domain(self, model: ModelModel) -> Model:
        return Model(
            id=model.id,
            name=model.name,
            username_variants=model.username_variants,
            tags=model.tags,
        )

    def _to_db_model(self, entity: Model) -> ModelModel:
        return ModelModel(
            name=entity.name,
            username_variants=entity.username_variants,
            tags=entity.tags,
        )
