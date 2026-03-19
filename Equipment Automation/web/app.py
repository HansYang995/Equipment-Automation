from __future__ import annotations

from flask import Flask, render_template
from flask_socketio import SocketIO

from utils.storage import device_data

app = Flask(__name__)
socketio = SocketIO(app, async_mode='threading')
_background_started = False


@app.route('/')
def index():
    return render_template('index.html')


def background_thread() -> None:
    while True:
        socketio.emit('update', device_data.snapshot())
        socketio.sleep(1)


def ensure_background_thread() -> None:
    global _background_started
    if _background_started:
        return
    socketio.start_background_task(background_thread)
    _background_started = True
