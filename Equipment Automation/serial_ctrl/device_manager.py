from __future__ import annotations

import threading
import time

import serial

from utils.storage import device_data


class GPSDevice:
    def __init__(self, serial_port: str, baud: int = 115200, imei: str | None = None):
        self.ser = serial.Serial(serial_port, baud, timeout=1)
        self.imei = imei
        self.lock = threading.Lock()

    def send_at(self, cmd: str, expect: str | None = None, timeout: int = 5) -> str | None:
        with self.lock:
            self.ser.write((cmd + '\r\n').encode())
            start = time.time()
            while time.time() - start < timeout:
                line = self.ser.readline().decode(errors='ignore').strip()
                if line and (expect is None or expect in line):
                    return line
            return None

    def wait_for_data(self, timeout: int = 10) -> dict:
        """等待服务器收到该IMEI的数据。"""
        start = time.time()
        while time.time() - start < timeout:
            payload = device_data.get(self.imei)
            if payload is not None:
                return payload
            time.sleep(0.2)
        raise TimeoutError(f'设备 {self.imei} 未收到上传数据')
