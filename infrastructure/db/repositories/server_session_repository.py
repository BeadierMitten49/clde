from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.dialects.sqlite import insert

from domain.repositories.server_session_repository import ServerSessionRepository
from infrastructure.db.models.server_session import ServerSessionModel


class SQLiteServerSessionRepository:

    def __init__(self, session_factory: sessionmaker[Session]):
        self._session_factory = session_factory

    def get(self, account_id: int) -> str | None:
        with self._session_factory() as session:
            row = session.query(ServerSessionModel).filter_by(account_id=account_id).first()
            return row.session_string if row else None

    def save(self, account_id: int, session_string: str) -> None:
        with self._session_factory() as session:
            stmt = insert(ServerSessionModel).values(
                account_id=account_id,
                session_string=session_string,
            )
            stmt = stmt.on_conflict_do_update(
                index_elements=["account_id"],
                set_={"session_string": session_string},
            )
            session.execute(stmt)
            session.commit()

    def delete(self, account_id: int) -> None:
        with self._session_factory() as session:
            session.query(ServerSessionModel).filter_by(account_id=account_id).delete()
            session.commit()
