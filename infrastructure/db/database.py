from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session

from infrastructure.db.base import Base

# Import all models so they register with Base.metadata
import infrastructure.db.models.account  # noqa
import infrastructure.db.models.session  # noqa
import infrastructure.db.models.model  # noqa
import infrastructure.db.models.channel  # noqa
import infrastructure.db.models.main_channel  # noqa
import infrastructure.db.models.setting  # noqa
import infrastructure.db.models.channel_invite_link  # noqa
import infrastructure.db.models.server_session  # noqa


def create_db_engine(url: str):
    return create_engine(url)


def create_session_factory(engine) -> sessionmaker[Session]:
    return sessionmaker(bind=engine, expire_on_commit=False)


def init_db(engine) -> None:
    Base.metadata.create_all(engine)
