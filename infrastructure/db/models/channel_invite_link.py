from sqlalchemy import Integer, String, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column

from infrastructure.db.base import Base


class ChannelInviteLinkModel(Base):
    __tablename__ = "channel_invite_links"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    channel_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("channels.id", ondelete="CASCADE"),
        nullable=False,
        unique=True,
    )
    main_channel_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("main_channels.id", ondelete="CASCADE"),
        nullable=False,
    )
    link: Mapped[str] = mapped_column(String, nullable=False)
