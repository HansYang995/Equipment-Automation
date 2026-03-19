import threading
import yaml
from server.tcp_server import start_tcp_server
from web.app import socketio, app
from tests.test_suite import run_all_tests

if __name__ == '__main__':
    with open('config.yaml') as f:
        cfg = yaml.safe_load(f)

    # 启动服务器（后台线程）
    threading.Thread(target=start_tcp_server, args=(cfg['server']['host'], cfg['server']['port']), daemon=True).start()

    # 启动Web界面
    socketio.run(app, host='0.0.0.0', port=5000)