import struct
from .base import ParserBase

class KnightX100Parser(ParserBase):
    def _bcd_to_int(self, b: int) -> int:
        return ((b >> 4) * 10) + (b & 0x0F)

    def parse(self, raw_bytes: bytes) -> dict:
        if len(raw_bytes) < 20 or raw_bytes[0:3] != b'\x27\x27\x02':
            return None

        try:
            pkt_len = struct.unpack('>H', raw_bytes[3:5])[0]
            received_len = len(raw_bytes) - 5
            if received_len != pkt_len:
                print(f"[WARN] KnightX100 长度不匹配: 头标 {pkt_len}, 实际数据 {received_len} 字节（无CRC常见）")

            serial = struct.unpack('>H', raw_bytes[5:7])[0]
            imei_bytes = raw_bytes[7:15]
            imei = ''.join(f'{b>>4:01x}{b&0x0F:01x}' for b in imei_bytes).lstrip('0') or '0'

            gnss_status = raw_bytes[15]
            alarm_code = raw_bytes[16]

            # 时间 BCD 解码（关键修复）
            yy = self._bcd_to_int(raw_bytes[17])
            mm = self._bcd_to_int(raw_bytes[18])
            dd = self._bcd_to_int(raw_bytes[19])
            hh = self._bcd_to_int(raw_bytes[20])
            minute = self._bcd_to_int(raw_bytes[21])
            ss = self._bcd_to_int(raw_bytes[22])
            timestamp = f"20{yy:02d}-{mm:02d}-{dd:02d} {hh:02d}:{minute:02d}:{ss:02d}"

            altitude = struct.unpack('<f', raw_bytes[23:27])[0]
            longitude = struct.unpack('<f', raw_bytes[27:31])[0]
            latitude = struct.unpack('<f', raw_bytes[31:35])[0]

            speed_b = raw_bytes[35:37]
            speed_str = f'{speed_b[0]>>4:01x}{speed_b[0]&0x0F:01x}{speed_b[1]>>4:01x}{speed_b[1]&0x0F:01x}'
            speed = int(speed_str) / 10.0 if speed_str.isdigit() else 0.0

            direction = (raw_bytes[37] << 8) | raw_bytes[38]
            accel_raw = raw_bytes[39:44].hex()

            bat_byte = raw_bytes[44]
            battery_percent = 100 if bat_byte == 0 else max(0, 100 - bat_byte * 10)

            temp_byte = raw_bytes[45]
            temp_sign = -1 if (temp_byte & 0x80) else 1
            temperature = temp_sign * (temp_byte & 0x7F)

            front_light = raw_bytes[46]
            inner_bat_v = raw_bytes[47] / 10.0 if raw_bytes[47] != 0xFF else None
            solar_v = raw_bytes[48] / 10.0 if raw_bytes[48] != 0xFF else None

            odometer = struct.unpack('<I', raw_bytes[49:53])[0] if len(raw_bytes) >= 53 else 0

            status_byte = raw_bytes[53] if len(raw_bytes) > 53 else 0
            ignition_on = bool(status_byte & 0x04)

            lock_byte = raw_bytes[67] if len(raw_bytes) > 67 else 0xFF
            lock_status = f"0x{lock_byte:02X}"   # 后面可加完整 lock_map

            ign_on_interval = struct.unpack('>H', raw_bytes[55:57])[0] if len(raw_bytes) >= 57 else 0

            return {
                'imei': imei,
                'serial': serial,
                'timestamp': timestamp,
                'latitude': round(latitude, 6),
                'longitude': round(longitude, 6),
                'altitude_m': round(altitude, 4),
                'speed_kmh': round(speed, 1),
                'direction_deg': direction,
                'battery_percent': battery_percent,
                'temperature_c': temperature,
                'odometer_m': odometer,
                'ignition_on': ignition_on,
                'lock_status': lock_status,
                'gnss_status_raw': hex(gnss_status),
                'alarm_code': hex(alarm_code),
                'inner_battery_v': inner_bat_v,
                'solar_panel_v': solar_v,
                'accel_raw_hex': accel_raw,
                'ign_on_upload_sec': ign_on_interval,
                'raw_packet_hex': raw_bytes.hex()
            }
        except Exception as e:
            return {'error': str(e), 'raw_hex': raw_bytes.hex()}