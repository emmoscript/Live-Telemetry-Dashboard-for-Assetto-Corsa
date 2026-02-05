"""
Alert System - Componente Soft Real-Time
Maneja alertas priorizadas con filtro anti-spam
"""

import threading
import time
from collections import deque
from config import ALERT_COOLDOWN, PRIORITY_ALERT_SYSTEM

class AlertSystem:
    """Sistema de alertas con cola priorizada y anti-spam"""
    
    def __init__(self):
        self.alert_queue = deque()  # Cola de alertas
        self.last_alert_time = {}  # Última vez que se mostró cada tipo de alerta
        self.running = False
        self.dashboard = None  # Se establece desde Dashboard
        self.alert_history = []  # Historial para reportes
        
    def set_dashboard(self, dashboard):
        """Establece referencia al dashboard"""
        self.dashboard = dashboard
    
    def add_alert(self, alert):
        """Agrega una alerta a la cola priorizada"""
        # Insertar según prioridad (menor número = mayor prioridad)
        inserted = False
        for i, existing_alert in enumerate(self.alert_queue):
            if alert['priority'] < existing_alert['priority']:
                self.alert_queue.insert(i, alert)
                inserted = True
                break
        
        if not inserted:
            self.alert_queue.append(alert)
    
    def should_show_alert(self, alert):
        """Verifica si la alerta debe mostrarse (anti-spam)"""
        alert_key = alert.get('message', 'unknown')
        current_time = time.time()
        
        if alert_key in self.last_alert_time:
            time_since_last = current_time - self.last_alert_time[alert_key]
            if time_since_last < ALERT_COOLDOWN:
                return False  # Aún en cooldown
        
        self.last_alert_time[alert_key] = current_time
        return True
    
    def start(self):
        """Inicia el sistema de alertas"""
        self.running = True
        
        while self.running:
            if self.alert_queue:
                alert = self.alert_queue.popleft()
                
                # Verificar anti-spam
                if self.should_show_alert(alert):
                    # Agregar al historial
                    self.alert_history.append(alert)
                    
                    # Enviar al dashboard si está disponible
                    if self.dashboard:
                        self.dashboard.broadcast_alert(alert)
                    
                    print(f"[ALERTA {alert['type']}] {alert['message']}")
            else:
                time.sleep(0.01)  # 10ms si no hay alertas
    
    def get_alert_history(self):
        """Obtiene el historial de alertas para reportes"""
        return self.alert_history.copy()
    
    def stop(self):
        """Detiene el sistema de alertas"""
        self.running = False
        print(f"Alert System detenido. Total alertas: {len(self.alert_history)}")
