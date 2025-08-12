from flask import Flask, render_template
from flask_socketio import SocketIO
import threading
import time
from intrusion_detection import start_sniffing, stop_sniffing

app = Flask(__name__)
socketio = SocketIO(app)

# Global variable to hold the sniffing thread
sniffing_thread = None

@app.route('/')
def index():
    return render_template('index.html')

@socketio.on('start_sniffing')
def start_sniffing_thread():
    global sniffing_thread
    if sniffing_thread is None or not sniffing_thread.is_alive():
        sniffing_thread = threading.Thread(target=start_sniffing, args=(socketio,))
        sniffing_thread.start()
        socketio.emit('status', {'message': 'Sniffing started.'})

@socketio.on('stop_sniffing')
def stop_sniffing_thread():
    global sniffing_thread
    if sniffing_thread is not None and sniffing_thread.is_alive():
        stop_sniffing()  # Call the function to stop sniffing
        socketio.emit('status', {'message': 'Sniffing stopped.'})

if __name__ == '__main__':
    socketio.run(app, debug=True)
