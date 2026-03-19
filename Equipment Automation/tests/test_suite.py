# tests/test_suite.py
from concurrent.futures import ThreadPoolExecutor
from serial_ctrl.device_manager import GPSDevice
import yaml

with open('config.yaml') as f:
    config = yaml.safe_load(f)

devices = []
for d in config['devices']:
    dev = GPSDevice(d['port'], d['baud'], d.get('imei'))
    devices.append(dev)


def test_one_device(dev: GPSDevice):
    dev.send_at("AT+SERVER=192.168.1.100,8888")  # 设置本地服务器
    dev.send_at("AT+RESET")  # 触发重连/上传
    data = dev.wait_for_data(timeout=15)

    # 验证逻辑（示例）
    assert abs(data['lat'] - 22.5) < 0.01, "纬度不对"
    assert data['params']['param1'] == "expected_value"
    print(f"✅ 设备 {dev.imei} 测试通过")


with ThreadPoolExecutor(max_workers=8) as pool:  # 同时测8台
    pool.map(test_one_device, devices)