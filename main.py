"""
Sistema de Telemetría en Tiempo Real para Assetto Corsa
Punto de entrada principal
"""

import threading
import signal
import sys
import time
from datetime import datetime
from udp_listener import UDPListener
from parser import TelemetryParser
from rule_engine import RuleEngine
from alert_system import AlertSystem
from dashboard import Dashboard
from report_generator import ReportGenerator
from config import *

class TelemetrySystem:
    """Sistema principal de telemetría"""
    
    def __init__(self):
        self.running = False
        self.threads = []
        self.start_time = None
        
        # Componentes del sistema
        self.alert_system = AlertSystem()
        self.rule_engine = RuleEngine(self.alert_system)
        self.parser = TelemetryParser(self.rule_engine)
        self.udp_listener = UDPListener(self.parser)
        self.dashboard = Dashboard(self.alert_system)
        self.report_generator = ReportGenerator()
        
        # Conectar componentes
        self.parser.set_udp_listener(self.udp_listener)
        self.alert_system.set_dashboard(self.dashboard)
        self.rule_engine.set_dashboard(self.dashboard)
        
    def start(self):
        """Inicia todos los componentes del sistema"""
        print("Iniciando sistema de telemetría en tiempo real...")
        print(f"Escuchando en {UDP_HOST}:{UDP_PORT}")
        print(f"Dashboard disponible en http://{DASHBOARD_HOST}:{DASHBOARD_PORT}")
        
        self.running = True
        self.start_time = datetime.now()
        
        # Iniciar componentes en orden de prioridad
        # 1. UDP Listener (prioridad más alta)
        udp_thread = threading.Thread(target=self.udp_listener.start, daemon=True)
        udp_thread.start()
        self.threads.append(udp_thread)
        
        # 2. Parser
        parser_thread = threading.Thread(target=self.parser.start, daemon=True)
        parser_thread.start()
        self.threads.append(parser_thread)
        
        # 3. Rule Engine
        rule_thread = threading.Thread(target=self.rule_engine.start, daemon=True)
        rule_thread.start()
        self.threads.append(rule_thread)
        
        # 4. Alert System
        alert_thread = threading.Thread(target=self.alert_system.start, daemon=True)
        alert_thread.start()
        self.threads.append(alert_thread)
        
        # 5. Dashboard (no crítico)
        dashboard_thread = threading.Thread(target=self.dashboard.start, daemon=True)
        dashboard_thread.start()
        self.threads.append(dashboard_thread)
        
        print("Sistema iniciado. Presiona Ctrl+C para detener.")
        
    def stop(self):
        """Detiene todos los componentes"""
        print("\nDeteniendo sistema...")
        self.running = False
        
        end_time = datetime.now()
        
        # Detener componentes
        self.udp_listener.stop()
        self.parser.stop()
        self.rule_engine.stop()
        self.alert_system.stop()
        self.dashboard.stop()
        
        # Generar reporte de sesión
        if self.start_time:
            print("\nGenerando reporte de sesión...")
            alerts = self.alert_system.get_alert_history()
            total_packets = self.udp_listener.packet_count
            
            session_id = self.report_generator.save_session(
                self.start_time, end_time, total_packets, alerts
            )
            
            report = self.report_generator.generate_report(session_id)
            report_file = self.report_generator.save_report_to_file(session_id)
            
            print(f"✓ Reporte guardado en: {report_file}")
            print(f"  Duración: {report['duration_formatted']}")
            print(f"  Paquetes procesados: {report['total_packets']}")
            print(f"  Alertas generadas: {report['total_alerts']}")
        
        print("Sistema detenido.")

def signal_handler(sig, frame):
    """Maneja señales de interrupción"""
    print("\nSeñal de interrupción recibida")
    if 'system' in globals():
        system.stop()
    sys.exit(0)

if __name__ == "__main__":
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)
    
    system = TelemetrySystem()
    try:
        system.start()
        # Mantener el hilo principal vivo
        while system.running:
            threading.Event().wait(1)
    except KeyboardInterrupt:
        pass
    finally:
        system.stop()
