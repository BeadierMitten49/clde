from typing import List

from sqlalchemy.orm import sessionmaker, Session

from domain.models.main_channel import MainChannel
from domain.repositories.badges_main_channel_repository import BadgesMainChannelRepository
from infrastructure.db.models.main_channel import MainChannelModel
from infrastructure.db.repositories.main_channel_repository import SQLiteMainChannelRepository


class SQLiteBadgesMainChannelRepository(SQLiteMainChannelRepository, BadgesMainChannelRepository):

    def get_by_account_id(self, account_id: int) -> List[MainChannel]:
        with self._session_factory() as session:
            models = session.query(MainChannelModel).filter_by(account_id=account_id).all()
            return [self._to_domain(m) for m in models]
