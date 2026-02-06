"""
Dashboard - Servidor Flask + Socket.IO para el frontend de telemetría.
"""

from flask import Flask, render_template
from flask_socketio import SocketIO
from config import DASHBOARD_HOST, DASHBOARD_PORT

app = Flask(__name__)
app.config['SECRET_KEY'] = 'telemetry-secret-key'
socketio = SocketIO(app, cors_allowed_origins="*")


class Dashboard:
    def __init__(self, alert_system):
        self.alert_system = alert_system
        self.running = False
        self.app = app
        self.socketio = socketio
        self.current_telemetry = None

        @app.route('/')
        def index():
            return render_template('index.html')

        @socketio.on('connect')
        def handle_connect():
            print('Cliente conectado al dashboard')
            if self.current_telemetry:
                socketio.emit('telemetry_update', self.current_telemetry)

        @socketio.on('disconnect')
        def handle_disconnect():
            print('Cliente desconectado del dashboard')

    def broadcast_alert(self, alert):
        self.socketio.emit('alert', alert)

    def update_telemetry(self, telemetry_dict):
        self.current_telemetry = telemetry_dict
        self.socketio.emit('telemetry_update', telemetry_dict)

    def start(self):
        self.running = True
        print(f"✓ Dashboard en http://{DASHBOARD_HOST}:{DASHBOARD_PORT}")
        self.socketio.run(
            self.app,
            host=DASHBOARD_HOST,
            port=DASHBOARD_PORT,
            debug=False,
            use_reloader=False
        )

    def stop(self):
        self.running = False
        print("Dashboard detenido.")
