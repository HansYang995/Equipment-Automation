# parser/base.py
from abc import ABC, abstractmethod
from .knightx100 import KnightX100Parser


class ParserBase(ABC):
    @abstractmethod
    def parse(self, raw_bytes: bytes) -> dict:
        pass


# parser/gt06.py（示例，你把自己的协议实现成这个类即可）
class GT06Parser(ParserBase):
    def parse_packet(raw_bytes: bytes) -> dict:
        if len(raw_bytes) < 3:
            return None
        if raw_bytes[2] == 0x02:  # Position Message
            return KnightX100Parser().parse(raw_bytes)
        # 以后加其他消息类型（登录、心跳等）只需 else if
        return {'unknown_type': raw_bytes[2], 'raw_hex': raw_bytes.hex()}
