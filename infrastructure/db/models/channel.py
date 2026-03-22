from datetime import datetime

from sqlalchemy import Integer, String, Enum, DateTime, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column

from infrastructure.db.base import Base
from domain.models.channel import ChannelStatus


class ChannelModel(Base):
    __tablename__ = "channels"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    tg_channel_id: Mapped[int] = mapped_column(Integer, nullable=False, unique=True)
    username: Mapped[str] = mapped_column(String, nullable=False, unique=True)
    account_id: Mapped[int] = mapped_column(Integer, ForeignKey("accounts.id", ondelete="SET NULL"), nullable=True)
    model_id: Mapped[int] = mapped_column(Integer, ForeignKey("models.id", ondelete="SET NULL"), nullable=True)
    main_channel_id: Mapped[int | None] = mapped_column(Integer, ForeignKey("main_channels.id", ondelete="SET NULL"), nullable=True)
    status: Mapped[ChannelStatus] = mapped_column(Enum(ChannelStatus), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=datetime.utcnow)