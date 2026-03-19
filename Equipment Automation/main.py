from __future__ import annotations

import logging
import threading
from pathlib import Path

import yaml

from server.tcp_server import start_tcp_server
from web.app import app, ensure_background_thread, socketio

CONFIG_PATH = Path(__file__).with_name('config.yaml')


def load_config() -> dict:
    with CONFIG_PATH.open(encoding='utf-8') as config_file:
        return yaml.safe_load(config_file)


if __name__ == '__main__':
    logging.basicConfig(level=logging.INFO, format='%(asctime)s %(levelname)s %(name)s - %(message)s')
    cfg = load_config()

    threading.Thread(
        target=start_tcp_server,
        args=(cfg['server']['host'], cfg['server']['port']),
        daemon=True,
    ).start()

    ensure_background_thread()
    socketio.run(app, host='0.0.0.0', port=5000)
