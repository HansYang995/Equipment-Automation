# serial_ctrl/device_manager.py
import serial
import time
from utils.storage import device_data
import threading

class GPSDevice:
    def __init__(self, serial_port: str, baud: int = 115200, imei: str = None):
        self.ser = serial.Serial(serial_port, baud, timeout=1)
        self.imei = imei
        self.lock = threading.Lock()

    def send_at(self, cmd: str, expect: str = None, timeout=5):
        with self.lock:
            self.ser.write((cmd + '\r\n').encode())
            start = time.time()
            while time.time() - start < timeout:
                line = self.ser.readline().decode(errors='ignore').strip()
                if line and (expect is None or expect in line):
                    return line
            return None

    def wait_for_data(self, timeout=10):
        """等待服务器收到该IMEI的数据"""
        start = time.time()
        while time.time() - start < timeout:
            if self.imei in device_data:
                return device_data[self.imei]
            time.sleep(0.2)
        raise TimeoutError(f"设备 {self.imei} 未收到上传数据")