from typing import List

from sqlalchemy.orm import sessionmaker, Session

from domain.models.account import Account, AccountStatus
from domain.repositories.account_repository import AccountRepository
from infrastructure.db.models.account import AccountModel


class SQLiteAccountRepository(AccountRepository):

    def __init__(self, session_factory: sessionmaker[Session]):
        self._session_factory = session_factory

    def get_by_id(self, id: int) -> Account | None:
        with self._session_factory() as session:
            model = session.get(AccountModel, id)
            return self._to_domain(model) if model else None

    def get_all(self) -> List[Account]:
        with self._session_factory() as session:
            models = session.query(AccountModel).all()
            return [self._to_domain(m) for m in models]

    def get_by_status(self, status: AccountStatus) -> List[Account]:
        with self._session_factory() as session:
            models = session.query(AccountModel).filter(AccountModel.status == status).all()
            return [self._to_domain(m) for m in models]

    def get_by_phone(self, phone: str) -> Account | None:
        with self._session_factory() as session:
            model = session.query(AccountModel).filter(AccountModel.phone == phone).first()
            return self._to_domain(model) if model else None

    def save(self, entity: Account) -> Account:
        with self._session_factory() as session:
            if entity.id is None:
                model = self._to_model(entity)
                session.add(model)
                session.flush()
                entity.id = model.id
            else:
                model = session.get(AccountModel, entity.id)
                model.phone = entity.phone
                model.status = entity.status
                model.last_used_at = entity.last_used_at
            session.commit()
            return entity

    def delete(self, id: int) -> None:
        with self._session_factory() as session:
            model = session.get(AccountModel, id)
            if model:
                session.delete(model)
                session.commit()

    def _to_domain(self, model: AccountModel) -> Account:
        return Account(
            id=model.id,
            phone=model.phone,
            status=model.status,
            last_used_at=model.last_used_at,
        )

    def _to_model(self, entity: Account) -> AccountModel:
        return AccountModel(
            phone=entity.phone,
            status=entity.status,
            last_used_at=entity.last_used_at,
        )
