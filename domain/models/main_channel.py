from dataclasses import dataclass
from enum import Enum
from typing import Optional

from .base import BaseEntity


class MainChannelStatus(Enum):
    ACTIVE = "active"
    BANNED = "banned"
    STANDBY = "standby"


@dataclass
class MainChannel(BaseEntity):
    tg_channel_id: Optional[int] = None
    username: str = ""
    status: MainChannelStatus = MainChannelStatus.ACTIVE
    account_id: Optional[int] = None
    current_link: str = ""
