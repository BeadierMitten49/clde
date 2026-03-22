from dataclasses import dataclass, field
from typing import List

from .base import BaseEntity


@dataclass
class Model(BaseEntity):
    name: str = ""
    username_variants: List[str] = field(default_factory=list)
    tags: List[str] = field(default_factory=list)
