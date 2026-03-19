from __future__ import annotations

import struct

from parser.base import parse_packet


def build_knight_packet() -> bytes:
    packet = bytearray(68)
    packet[0:3] = b'\x27\x27\x02'
    packet[3:5] = struct.pack('>H', 63)
    packet[5:7] = struct.pack('>H', 0x1234)
    packet[7:15] = bytes.fromhex('0869487060477873')
    packet[15] = 0x01
    packet[16] = 0x02
    packet[17:23] = bytes.fromhex('240315123456')
    packet[23:27] = struct.pack('<f', 123.4567)
    packet[27:31] = struct.pack('<f', 114.123456)
    packet[31:35] = struct.pack('<f', 22.54321)
    packet[35:37] = bytes.fromhex('0088')
    packet[37:39] = struct.pack('>H', 90)
    packet[39:44] = bytes.fromhex('0102030405')
    packet[44] = 0x03
    packet[45] = 0x1E
    packet[46] = 0x01
    packet[47] = 0x24
    packet[48] = 0x30
    packet[49:53] = struct.pack('<I', 12345)
    packet[53] = 0x04
    packet[55:57] = struct.pack('>H', 60)
    packet[67] = 0x0A
    return bytes(packet)


def test_parse_packet_uses_cached_parser_for_position_messages():
    parsed = parse_packet(build_knight_packet())

    assert parsed is not None
    assert parsed['imei'] == '869487060477873'
    assert parsed['serial'] == 0x1234
    assert parsed['timestamp'] == '2024-03-15 12:34:56'
    assert abs(parsed['latitude'] - 22.54321) < 1e-6
    assert abs(parsed['longitude'] - 114.123456) < 5e-6
    assert parsed['speed_kmh'] == 8.8
    assert parsed['ignition_on'] is True


def test_parse_packet_returns_unknown_message_payload_for_non_position_message():
    parsed = parse_packet(b'\x27\x27\x03\x00')

    assert parsed == {
        'unknown_type': 0x03,
        'raw_hex': '27270300',
    }
