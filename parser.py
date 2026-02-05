"""
Parser - Componente Hard Real-Time
Decodifica y valida paquetes UDP de Assetto Corsa
"""

import struct
import threading
import time
import os
import sys
from config import PACKET_FORMAT, PACKET_SIZE, PRIORITY_PARSER

class ACTelemetry:
    """Estructura de telemetría de Assetto Corsa"""
    
    def __init__(self, data_bytes):
        try:
            # Intentar formato completo primero (68 bytes)
            if len(data_bytes) == PACKET_SIZE:
                values = struct.unpack(PACKET_FORMAT, data_bytes)
                
                self.rpm = values[0]  # int32
                self.gear = values[1]  # int32 (0=R, 1-6=forward)
                self.speed_kmh = values[2]  # float
                self.throttle = values[3]  # float (0.0-1.0)
                self.brake = values[4]  # float (0.0-1.0)
                self.clutch = values[5]  # float
                self.engine_temp = values[6]  # float (°C)
                
                # 4 frenos: FL, FR, RL, RR
                self.brake_temp = list(values[7:11])  # 4 floats
                
                # 4 neumáticos: FL, FR, RL, RR
                self.tire_slip = list(values[11:15])  # 4 floats
                
                self.steering_angle = values[15]  # float (radianes)
                self.normalized_pos = values[16]  # float (0.0-1.0)
                self.lap_time = 0.0  # No incluido en formato de 17 valores
                
            # Formato básico de 12 bytes (3 int32)
            elif len(data_bytes) == 12:
                values = struct.unpack('<iii', data_bytes)
                counter = values[0]
                identifier = values[1]
                value = values[2]
                
                # Si es un paquete de control/keepalive, usar valores por defecto
                # TODO: Mapear estos valores a telemetría real si cambian al conducir
                self.rpm = 0
                self.gear = 0
                self.speed_kmh = 0.0
                self.throttle = 0.0
                self.brake = 0.0
                self.clutch = 0.0
                self.engine_temp = 80.0
                self.brake_temp = [200.0, 200.0, 150.0, 150.0]
                self.tire_slip = [0.0, 0.0, 0.0, 0.0]
                self.steering_angle = 0.0
                self.normalized_pos = 0.0
                self.lap_time = 0.0
                
                # Guardar valores raw para análisis
                self.raw_values = values
                
            else:
                raise ValueError(f"Tamaño de paquete no soportado: {len(data_bytes)} bytes")
            
            self.timestamp = time.time()
            
        except struct.error as e:
            raise ValueError(f"Error decodificando paquete: {e}")
    
    def validate(self):
        """Valida rangos de valores"""
        if not (0 <= self.rpm <= 15000):
            return False
        if not (-1 <= self.gear <= 7):  # -1 para reversa en algunas versiones
            return False
        if not (0 <= self.speed_kmh <= 400):
            return False
        if not (0.0 <= self.throttle <= 1.0):
            return False
        if not (0.0 <= self.brake <= 1.0):
            return False
        if not (0.0 <= self.normalized_pos <= 1.0):
            return False
        return True
    
    def to_dict(self):
        """Convierte a diccionario para JSON"""
        return {
            'rpm': self.rpm,
            'gear': self.gear,
            'speed_kmh': self.speed_kmh,
            'throttle': self.throttle,
            'brake': self.brake,
            'clutch': self.clutch,
            'engine_temp': self.engine_temp,
            'brake_temp': self.brake_temp,
            'tire_slip': self.tire_slip,
            'steering_angle': self.steering_angle,
            'normalized_pos': self.normalized_pos,
            'lap_time': self.lap_time,
            'timestamp': self.timestamp
        }

class TelemetryParser:
    """Parser de telemetría con prioridad RT"""
    
    def __init__(self, rule_engine):
        self.rule_engine = rule_engine
        self.udp_listener = None  # Se establece desde main
        self.running = False
        self.parsed_count = 0
        self.invalid_count = 0
        self.buffer = None  # Double buffering para Rule Engine
        
    def set_udp_listener(self, udp_listener):
        """Establece referencia al UDP Listener"""
        self.udp_listener = udp_listener
    
    def configure_rt_priority(self):
        """Configura prioridad de tiempo real"""
        try:
            if sys.platform == 'linux':
                SCHED_FIFO = 1
                param = os.sched_param(PRIORITY_PARSER)
                os.sched_setscheduler(0, SCHED_FIFO, param)
                print(f"✓ Parser configurado con prioridad RT: {PRIORITY_PARSER}")
            elif sys.platform == 'win32':
                import ctypes
                kernel32 = ctypes.windll.kernel32
                thread_handle = kernel32.GetCurrentThread()
                kernel32.SetThreadPriority(thread_handle, 2)
        except Exception as e:
            print(f"⚠ Error configurando prioridad Parser: {e}")
    
    def start(self):
        """Inicia el parser"""
        self.configure_rt_priority()
        self.running = True
        
        while self.running:
            if self.udp_listener:
                packet_data = self.udp_listener.get_next_packet()
                
                if packet_data:
                    data_bytes, recv_timestamp = packet_data
                    
                    try:
                        # Decodificar paquete
                        telemetry = ACTelemetry(data_bytes)
                        
                        # Validar datos
                        if telemetry.validate():
                            # Calcular latencia
                            latency = (time.time() - recv_timestamp) * 1000  # ms
                            
                            # Enviar a Rule Engine
                            self.rule_engine.process_telemetry(telemetry)
                            self.parsed_count += 1
                            if self.parsed_count <= 10 or self.parsed_count % 100 == 0:
                                print(f"[PARSER] Telemetría #{self.parsed_count} parseada: RPM={telemetry.rpm}, Speed={telemetry.speed_kmh:.1f} km/h")
                        else:
                            self.invalid_count += 1
                            
                    except ValueError as e:
                        self.invalid_count += 1
                        if self.invalid_count % 100 == 0:  # Log cada 100 errores
                            print(f"⚠ Errores de parsing: {e}")
                    except Exception as e:
                        self.invalid_count += 1
                        print(f"⚠ Error procesando telemetría: {e}")
            else:
                time.sleep(0.001)  # Esperar 1ms si no hay listener
    
    def stop(self):
        """Detiene el parser"""
        self.running = False
        print(f"Parser detenido. Paquetes parseados: {self.parsed_count}, Inválidos: {self.invalid_count}")
