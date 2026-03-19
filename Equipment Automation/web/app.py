# web/app.py
from flask import Flask, render_template
from flask_socketio import SocketIO
from utils.storage import device_data
import threading

app = Flask(__name__)
socketio = SocketIO(app, async_mode='eventlet')

@app.route('/')
def index():
    return render_template('index.html')

def background_thread():
    while True:
        socketio.emit('update', list(device_data.values()))
        socketio.sleep(1)

threading.Thread(target=background_thread, daemon=True).start()
socketio.run(app, host='0.0.0.0', port=5000)