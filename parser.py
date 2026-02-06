"""
Parser - Decodifica paquetes de telemetría de Assetto Corsa (formato nativo 328/336 bytes).
"""

import time
import os
import sys
from config import PRIORITY_PARSER
from ac_connector import parse_data_update as ac_parse_data_update

AC_UPDATE_PACKET_SIZE = 336
AC_UPDATE_PAYLOAD_SIZE = 328


class ACTelemetry:
    """Estructura de telemetría para el dashboard y el rule engine."""

    @classmethod
    def from_ac_socket(cls, ac_dict: dict):
        """
        Build ACTelemetry from parsed Assetto Corsa native socket dict (ac_connector.parse_data_update).
        AC native format does not include engine_temp or brake_temp; we use defaults for rules.
        """
        self = cls.__new__(cls)
        self.rpm = int(ac_dict.get('engine_rpm', 0))
        # AC gear: 0=R, 1=N, 2=1st, 3=2nd, 4=3rd... (raw = display + 1 for forward gears). We store -1=R, 0=N, 1-6=gears.
        raw_gear = int(ac_dict.get('gear', 0))
        if raw_gear >= 0x80000000:
            self.gear = -1
        elif raw_gear == 0:
            self.gear = -1
        elif raw_gear == 1:
            self.gear = 0
        elif 2 <= raw_gear <= 7:
            self.gear = raw_gear - 1
        else:
            self.gear = 0
        self.speed_kmh = float(ac_dict.get('speed_kmh', 0))
        self.throttle = float(ac_dict.get('gas', 0))
        self.brake = float(ac_dict.get('brake', 0))
        self.clutch = float(ac_dict.get('clutch', 0))
        self.engine_temp = 80.0   # AC socket no envía; valor por defecto
        self.brake_temp = [200.0, 200.0, 150.0, 150.0]  # AC socket no envía; por defecto
        self.tire_slip = list(ac_dict.get('tyre_slip', [0.0, 0.0, 0.0, 0.0]))
        self.steering_angle = float(ac_dict.get('steer', 0))
        pos = float(ac_dict.get('car_position_normalized', 0))
        self.normalized_pos = max(0.0, min(1.0, pos))
        self.lap_time = float(ac_dict.get('lap_time', 0)) / 1000.0 if ac_dict.get('lap_time') else 0.0
        self.last_lap_ms = int(ac_dict.get('last_lap', 0))
        self.best_lap_ms = int(ac_dict.get('best_lap', 0))
        self.lap_count = int(ac_dict.get('lap_count', 0))
        self.in_pit = bool(ac_dict.get('in_pit', False))
        self.abs_enabled = bool(ac_dict.get('abs_enabled', False))
        self.abs_in_action = bool(ac_dict.get('abs_in_action', False))
        self.tc_enabled = bool(ac_dict.get('tc_enabled', False))
        self.tc_in_action = bool(ac_dict.get('tc_in_action', False))
        self.engine_limiter_on = bool(ac_dict.get('engine_limiter_on', False))
        self.acc_g_vertical = float(ac_dict.get('acc_g_vertical', 0))
        self.acc_g_horizontal = float(ac_dict.get('acc_g_horizontal', 0))
        self.acc_g_frontal = float(ac_dict.get('acc_g_frontal', 0))
        self.slip_angle = list(ac_dict.get('slip_angle', [0.0]*4))
        self.slip_ratio = list(ac_dict.get('slip_ratio', [0.0]*4))
        self.steer = float(ac_dict.get('steer', 0))
        self.speed_mph = float(ac_dict.get('speed_mph', 0))
        self.speed_ms = float(ac_dict.get('speed_ms', 0))
        self.cg_height = float(ac_dict.get('cg_height', 0))
        self.wheel_angular_speed = list(ac_dict.get('wheel_angular_speed', [0.0]*4))
        self.car_slope = float(ac_dict.get('car_slope', 0))
        self.car_coordinates = list(ac_dict.get('car_coordinates', [0.0]*3))
        self.timestamp = time.time()
        return self
    
    def validate(self):
        """Valida rangos razonables (permisivo para no descartar datos válidos)."""
        if not (-100 <= self.rpm <= 25000):
            return False
        if not (-1 <= self.gear <= 6):
            return False
        if not (-10 <= self.speed_kmh <= 600):
            return False
        if not (-0.05 <= self.throttle <= 1.05):
            return False
        if not (-0.05 <= self.brake <= 1.05):
            return False
        if not (-0.05 <= self.normalized_pos <= 1.05):
            return False
        return True
    
    def to_dict(self):
        """Convierte a diccionario para JSON (dashboard + extra AC data)"""
        delta_to_best_ms = None
        lap_quality_pct = None
        if self.last_lap_ms and self.last_lap_ms > 0 and self.best_lap_ms and self.best_lap_ms > 0:
            delta_to_best_ms = self.last_lap_ms - self.best_lap_ms
            lap_quality_pct = min(100.0, (self.best_lap_ms / self.last_lap_ms) * 100.0)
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
            'last_lap_ms': self.last_lap_ms,
            'best_lap_ms': self.best_lap_ms,
            'lap_count': self.lap_count,
            'in_pit': self.in_pit,
            'abs_enabled': self.abs_enabled,
            'abs_in_action': self.abs_in_action,
            'tc_enabled': self.tc_enabled,
            'tc_in_action': self.tc_in_action,
            'engine_limiter_on': self.engine_limiter_on,
            'acc_g_vertical': self.acc_g_vertical,
            'acc_g_horizontal': self.acc_g_horizontal,
            'acc_g_frontal': self.acc_g_frontal,
            'slip_angle': self.slip_angle,
            'slip_ratio': self.slip_ratio,
            'steer': self.steer,
            'speed_mph': self.speed_mph,
            'speed_ms': self.speed_ms,
            'cg_height': self.cg_height,
            'wheel_angular_speed': self.wheel_angular_speed,
            'car_slope': self.car_slope,
            'car_coordinates': self.car_coordinates,
            'timestamp': self.timestamp,
            'delta_to_best_ms': delta_to_best_ms,
            'lap_quality_pct': lap_quality_pct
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
                # Tomar solo el paquete más reciente (drenar cola) para minimizar delay
                packet_data = None
                while True:
                    p = self.udp_listener.get_next_packet()
                    if not p:
                        break
                    packet_data = p
                if packet_data:
                    data_bytes, recv_timestamp = packet_data
                    if len(data_bytes) in (AC_UPDATE_PACKET_SIZE, AC_UPDATE_PAYLOAD_SIZE):
                        try:
                            parsed = ac_parse_data_update(data_bytes)
                            telemetry = ACTelemetry.from_ac_socket(parsed)
                            if telemetry.validate():
                                self.rule_engine.process_telemetry(telemetry)
                                self.parsed_count += 1
                            else:
                                self.invalid_count += 1
                        except Exception as e:
                            self.invalid_count += 1
            else:
                time.sleep(0.001)
    
    def stop(self):
        """Detiene el parser"""
        self.running = False
        print(f"Parser detenido. Paquetes parseados: {self.parsed_count}, Inválidos: {self.invalid_count}")
