"""
Rule Engine - Evalúa reglas de negocio y envía telemetría al dashboard.
"""

import time
import os
import sys
from collections import deque
from config import (
    PRIORITY_RULE_ENGINE_P1, RPM_MAX, ENGINE_TEMP_MAX, BRAKE_TEMP_MAX, TIRE_SLIP_THRESHOLD
)


class RuleEngine:
    """Motor de reglas con prioridades P1, P2, P3"""

    def __init__(self, alert_system):
        self.alert_system = alert_system
        self.dashboard = None
        self.running = False
        self.telemetry_queue = deque(maxlen=10)
        self.stats = {
            'total_processed': 0,
            'p1_alerts': 0,
            'p2_alerts': 0,
            'p3_stats': 0
        }

    def set_dashboard(self, dashboard):
        self.dashboard = dashboard

    def configure_rt_priority(self, priority):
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
            pass

    def process_telemetry(self, telemetry):
        self.telemetry_queue.append(telemetry)

    def evaluate_p1_rules(self, telemetry):
        alerts = []
        if telemetry.rpm > RPM_MAX:
            alerts.append({
                'type': 'P1', 'priority': 1,
                'message': f'⚠️ RPM CRÍTICO: {telemetry.rpm} RPM',
                'value': telemetry.rpm, 'threshold': RPM_MAX, 'timestamp': telemetry.timestamp
            })
        if telemetry.engine_temp > ENGINE_TEMP_MAX:
            alerts.append({
                'type': 'P1', 'priority': 1,
                'message': f'🔥 TEMPERATURA CRÍTICA: {telemetry.engine_temp:.1f}°C',
                'value': telemetry.engine_temp, 'threshold': ENGINE_TEMP_MAX, 'timestamp': telemetry.timestamp
            })
        max_brake_temp = max(telemetry.brake_temp)
        if max_brake_temp > BRAKE_TEMP_MAX:
            alerts.append({
                'type': 'P1', 'priority': 1,
                'message': f'🔥 FRENOS CRÍTICOS: {max_brake_temp:.1f}°C',
                'value': max_brake_temp, 'threshold': BRAKE_TEMP_MAX, 'timestamp': telemetry.timestamp
            })
        return alerts

    def evaluate_p2_rules(self, telemetry):
        alerts = []
        if telemetry.throttle > 0.3 and telemetry.brake > 0.3:
            alerts.append({
                'type': 'P2', 'priority': 2,
                'message': '⚠ Acelerador y freno simultáneos',
                'throttle': telemetry.throttle, 'brake': telemetry.brake, 'timestamp': telemetry.timestamp
            })
        max_slip = max(telemetry.tire_slip)
        if max_slip > TIRE_SLIP_THRESHOLD:
            alerts.append({
                'type': 'P2', 'priority': 2,
                'message': f'⚠ Slip excesivo: {max_slip:.3f}',
                'value': max_slip, 'threshold': TIRE_SLIP_THRESHOLD, 'timestamp': telemetry.timestamp
            })
        if telemetry.gear > 0 and telemetry.rpm < 2000 and telemetry.throttle > 0.5:
            alerts.append({
                'type': 'P2', 'priority': 2,
                'message': f'⚠ RPM bajas en marcha {telemetry.gear}',
                'rpm': telemetry.rpm, 'gear': telemetry.gear, 'timestamp': telemetry.timestamp
            })
        return alerts

    def evaluate_p3_rules(self, telemetry):
        self.stats['p3_stats'] += 1

    def start(self):
        self.configure_rt_priority(PRIORITY_RULE_ENGINE_P1)
        self.running = True
        last_dashboard_time = 0
        dashboard_interval = 0.016  # ~60 Hz para baja latencia (< 1 s delay)
        while self.running:
            if self.telemetry_queue:
                # Usar solo el dato más reciente para evitar delay (descartar cola antigua)
                while len(self.telemetry_queue) > 1:
                    self.telemetry_queue.popleft()
                telemetry = self.telemetry_queue.popleft()
                for alert in self.evaluate_p1_rules(telemetry):
                    self.alert_system.add_alert(alert)
                    self.stats['p1_alerts'] += 1
                for alert in self.evaluate_p2_rules(telemetry):
                    self.alert_system.add_alert(alert)
                    self.stats['p2_alerts'] += 1
                self.evaluate_p3_rules(telemetry)
                now = time.time()
                if self.dashboard and (now - last_dashboard_time) >= dashboard_interval:
                    self.dashboard.update_telemetry(telemetry.to_dict())
                    last_dashboard_time = now
                self.stats['total_processed'] += 1
            else:
                time.sleep(0.001)

    def stop(self):
        self.running = False
        print(f"Rule Engine detenido. Procesados: {self.stats['total_processed']}")
