from sqlalchemy import Integer, String, Enum, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column

from infrastructure.db.base import Base
from domain.models.main_channel import MainChannelStatus


class MainChannelModel(Base):
    __tablename__ = "main_channels"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    tg_channel_id: Mapped[int] = mapped_column(Integer, nullable=False, unique=True)
    username: Mapped[str] = mapped_column(String, nullable=False, unique=True)
    status: Mapped[MainChannelStatus] = mapped_column(Enum(MainChannelStatus), nullable=False)
    account_id: Mapped[int | None] = mapped_column(Integer, ForeignKey("accounts.id", ondelete="SET NULL"), nullable=True)
    current_link: Mapped[str | None] = mapped_column(String, nullable=True)