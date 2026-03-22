from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Optional

from .base import BaseEntity


class AccountStatus(Enum):
    ACTIVE = "active"
    BANNED = "banned"
    COOLDOWN = "cooldown"


@dataclass
class Account(BaseEntity):
    phone: str = ""
    status: AccountStatus = AccountStatus.ACTIVE
    last_used_at: Optional[datetime] = None
