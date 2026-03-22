from typing import List
from datetime import datetime

from sqlalchemy.orm import sessionmaker, Session

from domain.models.channel import Channel, ChannelStatus
from domain.repositories.channel_repository import ChannelRepository
from infrastructure.db.models.channel import ChannelModel


class SQLiteChannelRepository(ChannelRepository):

    def __init__(self, session_factory: sessionmaker[Session]):
        self._session_factory = session_factory

    def get_by_id(self, id: int) -> Channel | None:
        with self._session_factory() as session:
            model = session.get(ChannelModel, id)
            return self._to_domain(model) if model else None

    def get_all(self) -> List[Channel]:
        with self._session_factory() as session:
            models = session.query(ChannelModel).all()
            return [self._to_domain(m) for m in models]

    def get_by_status(self, status: ChannelStatus) -> List[Channel]:
        with self._session_factory() as session:
            models = session.query(ChannelModel).filter(ChannelModel.status == status).all()
            return [self._to_domain(m) for m in models]

    def get_by_account_id(self, account_id: int) -> List[Channel]:
        with self._session_factory() as session:
            models = session.query(ChannelModel).filter(ChannelModel.account_id == account_id).all()
            return [self._to_domain(m) for m in models]

    def get_by_model_id(self, model_id: int) -> List[Channel]:
        with self._session_factory() as session:
            models = session.query(ChannelModel).filter(ChannelModel.model_id == model_id).all()
            return [self._to_domain(m) for m in models]

    def get_by_main_channel_id(self, main_channel_id: int) -> List[Channel]:
        with self._session_factory() as session:
            models = session.query(ChannelModel).filter(ChannelModel.main_channel_id == main_channel_id).all()
            return [self._to_domain(m) for m in models]

    def count_by_account_id(self, account_id: int) -> int:
        with self._session_factory() as session:
            return session.query(ChannelModel).filter(ChannelModel.account_id == account_id).count()

    def save(self, entity: Channel) -> Channel:
        with self._session_factory() as session:
            if entity.id is None:
                model = self._to_db_model(entity)
                session.add(model)
                session.flush()
                entity.id = model.id
            else:
                model = session.get(ChannelModel, entity.id)
                model.tg_channel_id = entity.tg_channel_id
                model.username = entity.username
                model.account_id = entity.account_id
                model.model_id = entity.model_id
                model.main_channel_id = entity.main_channel_id
                model.status = entity.status
            session.commit()
            return entity

    def delete(self, id: int) -> None:
        with self._session_factory() as session:
            model = session.get(ChannelModel, id)
            if model:
                session.delete(model)
                session.commit()

    def _to_domain(self, model: ChannelModel) -> Channel:
        return Channel(
            id=model.id,
            tg_channel_id=model.tg_channel_id,
            username=model.username,
            account_id=model.account_id,
            model_id=model.model_id,
            main_channel_id=model.main_channel_id,
            status=model.status,
            created_at=model.created_at,
        )

    def _to_db_model(self, entity: Channel) -> ChannelModel:
        return ChannelModel(
            tg_channel_id=entity.tg_channel_id,
            username=entity.username,
            account_id=entity.account_id,
            model_id=entity.model_id,
            main_channel_id=entity.main_channel_id,
            status=entity.status,
            created_at=entity.created_at or datetime.utcnow(),
        )