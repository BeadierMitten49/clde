from typing import List

from sqlalchemy.orm import sessionmaker, Session

from domain.models.main_channel import MainChannel, MainChannelStatus
from domain.repositories.main_channel_repository import MainChannelRepository
from infrastructure.db.models.main_channel import MainChannelModel


class SQLiteMainChannelRepository(MainChannelRepository):

    def __init__(self, session_factory: sessionmaker[Session]):
        self._session_factory = session_factory

    def get_by_id(self, id: int) -> MainChannel | None:
        with self._session_factory() as session:
            model = session.get(MainChannelModel, id)
            return self._to_domain(model) if model else None

    def get_all(self) -> List[MainChannel]:
        with self._session_factory() as session:
            models = session.query(MainChannelModel).all()
            return [self._to_domain(m) for m in models]

    def get_by_status(self, status: MainChannelStatus) -> List[MainChannel]:
        with self._session_factory() as session:
            models = session.query(MainChannelModel).filter(MainChannelModel.status == status).all()
            return [self._to_domain(m) for m in models]

    def save(self, entity: MainChannel) -> MainChannel:
        with self._session_factory() as session:
            if entity.id is None:
                model = self._to_db_model(entity)
                session.add(model)
                session.flush()
                entity.id = model.id
            else:
                model = session.get(MainChannelModel, entity.id)
                model.tg_channel_id = entity.tg_channel_id
                model.username = entity.username
                model.status = entity.status
                model.account_id = entity.account_id
                model.current_link = entity.current_link
            session.commit()
            return entity

    def delete(self, id: int) -> None:
        with self._session_factory() as session:
            model = session.get(MainChannelModel, id)
            if model:
                session.delete(model)
                session.commit()

    def _to_domain(self, model: MainChannelModel) -> MainChannel:
        return MainChannel(
            id=model.id,
            tg_channel_id=model.tg_channel_id,
            username=model.username,
            status=model.status,
            account_id=model.account_id,
            current_link=model.current_link,
        )

    def _to_db_model(self, entity: MainChannel) -> MainChannelModel:
        return MainChannelModel(
            tg_channel_id=entity.tg_channel_id,
            username=entity.username,
            status=entity.status,
            account_id=entity.account_id,
            current_link=entity.current_link or "",
        )

    def get_active(self) -> List[MainChannel]:
        return self.get_by_status(MainChannelStatus.ACTIVE)
