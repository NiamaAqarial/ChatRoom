from flask import Flask, render_template, request
from flask_socketio import SocketIO, emit, send
import threading

app = Flask(__name__)
app = Flask(__name__, static_folder='static')
app.config['SECRET_KEY'] = 'your-secret-key'  # Replace with a secure key
socketio = SocketIO(app)

clients = []
aliases = []

# Broadcast message to all connected clients
def broadcast(message, sender_sid=None):
    for client in clients:
        if client != sender_sid:  # Avoid echoing to sender
            socketio.emit('message', message, room=client)

# Handle client disconnection
@socketio.on('disconnect')
def handle_disconnect():
    if request.sid in clients:
        index = clients.index(request.sid)
        alias = aliases[index]
        clients.remove(request.sid)
        aliases.remove(alias)
        broadcast(f'{alias} has left the chat room')

# Handle new client connection
@socketio.on('connect')
def handle_connect():
    print(f"New connection from {request.sid}")
    emit('alias?', 'Please send your alias')

# Handle alias submission
@socketio.on('alias')
def handle_alias(alias):
    if alias not in aliases:
        clients.append(request.sid)
        aliases.append(alias)
        print(f'The alias of this client is {alias}')
        broadcast(f'{alias} has connected to the chat room')
        emit('message', 'You are now connected!')
    else:
        emit('error', 'Alias already taken. Please choose another.')

# Handle incoming messages
@socketio.on('message')
def handle_message(data):
    if request.sid in clients:
        index = clients.index(request.sid)
        alias = aliases[index]
        message = f'{alias}: {data}'
        broadcast(message)
        #socketio.emit('message', message, broadcast=True, skip_sid=request.sid)

# Serve the web interface
@app.route('/')
def index():
    return render_template('index.html')

if __name__ == '__main__':
    print("Server is running and listening...")
    socketio.run(app, host='127.0.0.1', port=59000, debug=True)