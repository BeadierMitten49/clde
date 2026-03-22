from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.dialects.sqlite import insert

from domain.repositories.settings_repository import SettingsRepository
from infrastructure.db.models.setting import SettingModel


class SQLiteSettingsRepository:

    def __init__(self, session_factory: sessionmaker[Session]):
        self._session_factory = session_factory

    def get(self, key: str, category: str) -> str | None:
        with self._session_factory() as session:
            row = session.query(SettingModel).filter_by(category=category, key=key).first()
            return row.value if row else None

    def set(self, key: str, value: str, category: str) -> None:
        with self._session_factory() as session:
            stmt = insert(SettingModel).values(category=category, key=key, value=value)
            stmt = stmt.on_conflict_do_update(
                index_elements=["category", "key"],
                set_={"value": value},
            )
            session.execute(stmt)
            session.commit()

    def get_all(self, category: str) -> dict[str, str]:
        with self._session_factory() as session:
            rows = session.query(SettingModel).filter_by(category=category).all()
            return {row.key: row.value for row in rows}
