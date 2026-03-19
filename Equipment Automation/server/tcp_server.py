from __future__ import annotations

import logging
import socketserver

from parser.base import parse_packet
from utils.storage import device_data

LOGGER = logging.getLogger(__name__)


class GPSHandler(socketserver.BaseRequestHandler):
    def handle(self) -> None:
        while True:
            try:
                data = self.request.recv(1024)
                if not data:
                    break

                parsed = parse_packet(data)
                if not parsed or 'imei' not in parsed:
                    continue

                device_data.update(parsed['imei'], parsed)
                ack = self._build_ack(parsed)
                self.request.sendall(ack)
                LOGGER.info('已回复 ACK 给 %s', parsed['imei'])
            except ConnectionError:
                break
            except Exception:
                LOGGER.exception('处理设备 %s 请求失败', self.client_address)
                break

    @staticmethod
    def _build_ack(parsed: dict) -> bytes:
        return bytes.fromhex(f"272702000f{parsed['serial']:04x}") + bytes.fromhex(parsed['raw_packet_hex'][14:30])


class ThreadedTCPServer(socketserver.ThreadingMixIn, socketserver.TCPServer):
    daemon_threads = True
    allow_reuse_address = True


def start_tcp_server(host: str = '192.168.6.50', port: int = 8888) -> None:
    with ThreadedTCPServer((host, port), GPSHandler) as server:
        LOGGER.info('本地GPS模拟平台已启动 → %s:%s', host, port)
        server.serve_forever()
