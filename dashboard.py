"""
Dashboard - Componente No Crítico
Servidor Flask con Socket.IO para visualización en tiempo real
"""

import flask
from flask import Flask, render_template
from flask_socketio import SocketIO, emit
import threading
import time
from config import DASHBOARD_HOST, DASHBOARD_PORT

app = Flask(__name__)
app.config['SECRET_KEY'] = 'telemetry-secret-key'
socketio = SocketIO(app, cors_allowed_origins="*")

class Dashboard:
    """Dashboard web para visualización de telemetría"""
    
    def __init__(self, alert_system):
        self.alert_system = alert_system
        self.running = False
        self.app = app
        self.socketio = socketio
        self.current_telemetry = None
        
        # Configurar rutas
        @app.route('/')
        def index():
            return render_template('index.html')
        
        @socketio.on('connect')
        def handle_connect():
            print('Cliente conectado al dashboard')
            if self.current_telemetry:
                emit('telemetry_update', self.current_telemetry)
        
        @socketio.on('disconnect')
        def handle_disconnect():
            print('Cliente desconectado del dashboard')
    
    def broadcast_alert(self, alert):
        """Envía una alerta a todos los clientes conectados"""
        self.socketio.emit('alert', alert)
    
    def update_telemetry(self, telemetry_dict):
        """Actualiza la telemetría actual y la envía a los clientes"""
        self.current_telemetry = telemetry_dict
        self.socketio.emit('telemetry_update', telemetry_dict)
    
    def start(self):
        """Inicia el servidor Flask"""
        self.running = True
        print(f"✓ Dashboard iniciado en http://{DASHBOARD_HOST}:{DASHBOARD_PORT}")
        self.socketio.run(
            self.app,
            host=DASHBOARD_HOST,
            port=DASHBOARD_PORT,
            debug=False,
            use_reloader=False
        )
    
    def stop(self):
        """Detiene el dashboard"""
        self.running = False
        print("Dashboard detenido")
