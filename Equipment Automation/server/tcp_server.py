import socketserver
import threading
from parser.base import parse_packet  # 后面实现
from utils.storage import device_data  # 共享dict


class GPSHandler(socketserver.BaseRequestHandler):
    def handle(self):
        while True:
            try:
                data = self.request.recv(1024)
                if not data: break
                parsed = parse_packet(data)
                if parsed and 'imei' in parsed:
                    device_data[parsed['imei']] = parsed

                    # 自动回复 Position Message Response（和设备日志完全一致）
                    ack = bytes.fromhex(f"272702000f{parsed['serial']:04x}") + bytes.fromhex(
                        parsed['raw_packet_hex'][14:30])  # serial + IMEI
                    self.request.sendall(ack)
                    print(f"已回复 ACK 给 {parsed['imei']}")
            except:
                break


class ThreadedTCPServer(socketserver.ThreadingMixIn, socketserver.TCPServer):
    pass


def start_tcp_server(host='192.168.6.50', port=8888):
    server = ThreadedTCPServer((host, port), GPSHandler)
    print(f"本地GPS模拟平台已启动 → {host}:{port}")
    server.serve_forever()
