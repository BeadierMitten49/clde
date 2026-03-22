from sqlalchemy.orm import sessionmaker, Session

from domain.services.session_repository import SessionRepository
from infrastructure.db.models.session import SessionModel


class SQLiteSessionRepository(SessionRepository):

    def __init__(self, session_factory: sessionmaker[Session]):
        self._session_factory = session_factory

    def save(self, account_id: int, session_string: str) -> None:
        with self._session_factory() as session:
            model = session.query(SessionModel).filter(SessionModel.account_id == account_id).first()
            if model:
                model.session_string = session_string
            else:
                session.add(SessionModel(account_id=account_id, session_string=session_string))
            session.commit()

    def get(self, account_id: int) -> str | None:
        with self._session_factory() as session:
            model = session.query(SessionModel).filter(SessionModel.account_id == account_id).first()
            return model.session_string if model else None

    def delete(self, account_id: int) -> None:
        with self._session_factory() as session:
            model = session.query(SessionModel).filter(SessionModel.account_id == account_id).first()
            if model:
                session.delete(model)
                session.commit()