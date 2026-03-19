from __future__ import annotations

from abc import ABC, abstractmethod
from functools import lru_cache
from typing import Final


class ParserBase(ABC):
    @abstractmethod
    def parse(self, raw_bytes: bytes) -> dict | None:
        """Parse a raw packet and return a structured payload when supported."""


POSITION_MESSAGE_TYPE: Final[int] = 0x02


@lru_cache(maxsize=1)
def _get_knight_parser() -> ParserBase:
    from .knightx100 import KnightX100Parser

    return KnightX100Parser()


def parse_packet(raw_bytes: bytes) -> dict | None:
    if len(raw_bytes) < 3:
        return None

    message_type = raw_bytes[2]
    if message_type == POSITION_MESSAGE_TYPE:
        return _get_knight_parser().parse(raw_bytes)

    return {
        'unknown_type': message_type,
        'raw_hex': raw_bytes.hex(),
    }
