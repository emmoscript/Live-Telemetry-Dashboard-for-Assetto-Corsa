"""
Rule Engine - Componente Hard Real-Time
Evalúa reglas de negocio con diferentes prioridades
"""

import threading
import time
import os
import sys
from collections import deque
from config import (
    PRIORITY_RULE_ENGINE_P1, PRIORITY_RULE_ENGINE_P2, PRIORITY_RULE_ENGINE_P3,
    RPM_MAX, ENGINE_TEMP_MAX, BRAKE_TEMP_MAX, TIRE_SLIP_THRESHOLD
)

class RuleEngine:
    """Motor de reglas con prioridades P1, P2, P3"""
    
    def __init__(self, alert_system):
        self.alert_system = alert_system
        self.dashboard = None  # Se establece desde main
        self.running = False
        self.telemetry_queue = deque(maxlen=10)  # Cola lock-free
        self.stats = {
            'total_processed': 0,
            'p1_alerts': 0,
            'p2_alerts': 0,
            'p3_stats': 0
        }
    
    def set_dashboard(self, dashboard):
        """Establece referencia al dashboard"""
        self.dashboard = dashboard
        
    def configure_rt_priority(self, priority):
        """Configura prioridad de tiempo real"""
        try:
            if sys.platform == 'linux':
                SCHED_FIFO = 1
                param = os.sched_param(priority)
                os.sched_setscheduler(0, SCHED_FIFO, param)
            elif sys.platform == 'win32':
                import ctypes
                kernel32 = ctypes.windll.kernel32
                thread_handle = kernel32.GetCurrentThread()
                kernel32.SetThreadPriority(thread_handle, 2)
        except Exception:
            pass  # Silenciar errores de prioridad
    
    def process_telemetry(self, telemetry):
        """Agrega telemetría a la cola de procesamiento"""
        self.telemetry_queue.append(telemetry)
    
    def evaluate_p1_rules(self, telemetry):
        """Evalúa reglas P1 (críticas) - Deadline 16ms"""
        alerts = []
        
        # Regla P1.1: RPM excesivas
        if telemetry.rpm > RPM_MAX:
            alerts.append({
                'type': 'P1',
                'priority': 1,
                'message': f'⚠️ RPM CRÍTICO: {telemetry.rpm} RPM',
                'value': telemetry.rpm,
                'threshold': RPM_MAX,
                'timestamp': telemetry.timestamp
            })
        
        # Regla P1.2: Temperatura del motor peligrosa
        if telemetry.engine_temp > ENGINE_TEMP_MAX:
            alerts.append({
                'type': 'P1',
                'priority': 1,
                'message': f'🔥 TEMPERATURA CRÍTICA: {telemetry.engine_temp:.1f}°C',
                'value': telemetry.engine_temp,
                'threshold': ENGINE_TEMP_MAX,
                'timestamp': telemetry.timestamp
            })
        
        # Regla P1.3: Temperatura de frenos peligrosa
        max_brake_temp = max(telemetry.brake_temp)
        if max_brake_temp > BRAKE_TEMP_MAX:
            alerts.append({
                'type': 'P1',
                'priority': 1,
                'message': f'🔥 FRENOS CRÍTICOS: {max_brake_temp:.1f}°C',
                'value': max_brake_temp,
                'threshold': BRAKE_TEMP_MAX,
                'timestamp': telemetry.timestamp
            })
        
        return alerts
    
    def evaluate_p2_rules(self, telemetry):
        """Evalúa reglas P2 (media prioridad) - Deadline 16ms"""
        alerts = []
        
        # Regla P2.1: Inputs contradictorios (acelerador + freno simultáneos)
        if telemetry.throttle > 0.3 and telemetry.brake > 0.3:
            alerts.append({
                'type': 'P2',
                'priority': 2,
                'message': '⚠ Acelerador y freno simultáneos',
                'throttle': telemetry.throttle,
                'brake': telemetry.brake,
                'timestamp': telemetry.timestamp
            })
        
        # Regla P2.2: Slip excesivo en neumáticos
        max_slip = max(telemetry.tire_slip)
        if max_slip > TIRE_SLIP_THRESHOLD:
            alerts.append({
                'type': 'P2',
                'priority': 2,
                'message': f'⚠ Slip excesivo: {max_slip:.3f}',
                'value': max_slip,
                'threshold': TIRE_SLIP_THRESHOLD,
                'timestamp': telemetry.timestamp
            })
        
        # Regla P2.3: Cambio de marcha ineficiente (RPM muy bajas)
        if telemetry.gear > 0 and telemetry.rpm < 2000 and telemetry.throttle > 0.5:
            alerts.append({
                'type': 'P2',
                'priority': 2,
                'message': f'⚠ RPM bajas en marcha {telemetry.gear}',
                'rpm': telemetry.rpm,
                'gear': telemetry.gear,
                'timestamp': telemetry.timestamp
            })
        
        return alerts
    
    def evaluate_p3_rules(self, telemetry):
        """Evalúa reglas P3 (baja prioridad) - Solo estadísticas"""
        # Estas reglas solo acumulan estadísticas, no generan alertas visuales
        self.stats['p3_stats'] += 1
        
        # Ejemplo: estadísticas de uso de frenos, throttle promedio, etc.
        # Se procesan en análisis post-sesión
    
    def start(self):
        """Inicia el motor de reglas"""
        self.configure_rt_priority(PRIORITY_RULE_ENGINE_P1)
        self.running = True
        
        while self.running:
            if self.telemetry_queue:
                telemetry = self.telemetry_queue.popleft()
                
                # Evaluar reglas en orden de prioridad
                # P1 (críticas)
                p1_alerts = self.evaluate_p1_rules(telemetry)
                for alert in p1_alerts:
                    self.alert_system.add_alert(alert)
                    self.stats['p1_alerts'] += 1
                
                # P2 (media prioridad)
                p2_alerts = self.evaluate_p2_rules(telemetry)
                for alert in p2_alerts:
                    self.alert_system.add_alert(alert)
                    self.stats['p2_alerts'] += 1
                
                # P3 (baja prioridad - solo stats)
                self.evaluate_p3_rules(telemetry)
                
                # Enviar telemetría al dashboard
                if self.dashboard:
                    self.dashboard.update_telemetry(telemetry.to_dict())
                    if self.stats['total_processed'] < 10 or self.stats['total_processed'] % 100 == 0:
                        print(f"[RULE ENGINE] Enviando al dashboard: RPM={telemetry.rpm}, Speed={telemetry.speed_kmh:.1f}")
                
                self.stats['total_processed'] += 1
            else:
                time.sleep(0.001)  # 1ms si no hay datos
    
    def stop(self):
        """Detiene el motor de reglas"""
        self.running = False
        print(f"Rule Engine detenido. Procesados: {self.stats['total_processed']}, "
              f"P1: {self.stats['p1_alerts']}, P2: {self.stats['p2_alerts']}")
