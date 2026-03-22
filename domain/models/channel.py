from dataclasses import dataclass
from datetime import datetime
from enum import Enum
from typing import Optional

from .base import BaseEntity


class ChannelStatus(Enum):
    ACTIVE = "active"
    BANNED = "banned"
    SHADOW = "shadow"


@dataclass
class Channel(BaseEntity):
    tg_channel_id: Optional[int] = None
    username: str = ""
    account_id: Optional[int] = None
    model_id: Optional[int] = None
    main_channel_id: Optional[int] = None
    status: ChannelStatus = ChannelStatus.ACTIVE
    created_at: Optional[datetime] = None
