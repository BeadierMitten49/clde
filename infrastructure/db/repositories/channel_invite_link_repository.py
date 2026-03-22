from sqlalchemy.orm import sessionmaker, Session

from infrastructure.db.models.channel_invite_link import ChannelInviteLinkModel


class ChannelInviteLinkRepository:

    def __init__(self, session_factory: sessionmaker[Session]):
        self._session_factory = session_factory

    def get_by_channel_id(self, channel_id: int) -> ChannelInviteLinkModel | None:
        with self._session_factory() as session:
            return session.query(ChannelInviteLinkModel).filter_by(channel_id=channel_id).first()

    def get_by_main_channel_id(self, main_channel_id: int) -> list[ChannelInviteLinkModel]:
        with self._session_factory() as session:
            return session.query(ChannelInviteLinkModel).filter_by(main_channel_id=main_channel_id).all()

    def save(self, channel_id: int, main_channel_id: int, link: str) -> ChannelInviteLinkModel:
        with self._session_factory() as session:
            existing = session.query(ChannelInviteLinkModel).filter_by(channel_id=channel_id).first()
            if existing:
                existing.main_channel_id = main_channel_id
                existing.link = link
            else:
                existing = ChannelInviteLinkModel(
                    channel_id=channel_id,
                    main_channel_id=main_channel_id,
                    link=link,
                )
                session.add(existing)
            session.commit()
            session.refresh(existing)
            return existing

    def delete_by_channel_id(self, channel_id: int) -> None:
        with self._session_factory() as session:
            session.query(ChannelInviteLinkModel).filter_by(channel_id=channel_id).delete()
            session.commit()

    def delete_by_main_channel_id(self, main_channel_id: int) -> None:
        with self._session_factory() as session:
            session.query(ChannelInviteLinkModel).filter_by(main_channel_id=main_channel_id).delete()
            session.commit()
