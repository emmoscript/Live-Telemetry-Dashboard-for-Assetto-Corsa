"""
Lector de Shared Memory de Assetto Corsa - Versión Mejorada
Lee datos reales de AC y los envía al sistema
"""

import ctypes
import struct
import socket
import time
from config import UDP_HOST, UDP_PORT, PACKET_FORMAT

# Shared Memory de Assetto Corsa
SHM_NAME = "Local\\acpmf_physics"
SHM_SIZE = 324  # Tamaño del shared memory de AC (81 floats * 4 bytes)

# Estructura del shared memory de AC (basado en documentación oficial)
# Formato: 81 floats en little-endian
# Orden aproximado (puede variar según versión):
# 0-2: velocidad (x, y, z) m/s
# 3-5: aceleración (x, y, z) m/s²
# 6-8: velocidad angular (x, y, z) rad/s
# 9-11: posición (x, y, z) m
# 12-14: orientación (pitch, yaw, roll) rad
# 15-17: velocidad relativa (x, y, z) m/s
# 18-20: aceleración relativa (x, y, z) m/s²
# 21-23: velocidad angular relativa (x, y, z) rad/s
# 24-26: posición relativa (x, y, z) m
# 27-29: orientación relativa (pitch, yaw, roll) rad
# 30-33: temperatura de neumáticos (FL, FR, RL, RR) °C
# 34-37: presión de neumáticos (FL, FR, RL, RR) bar
# 38-41: wear de neumáticos (FL, FR, RL, RR) 0.0-1.0
# 42-45: temperatura de frenos (FL, FR, RL, RR) °C
# 46-49: wear de frenos (FL, FR, RL, RR) 0.0-1.0
# 50-53: temperatura de aceite/agua °C
# 54: RPM
# 55: turbo boost bar
# 56: fuel L
# 57: velocidad km/h
# 58: velocidad mph
# 59: throttle 0.0-1.0
# 60: brake 0.0-1.0
# 61: clutch 0.0-1.0
# 62: fuel consumption L/h
# 63: velocidad vertical m/s
# 64: velocidad lateral m/s
# 65: velocidad longitudinal m/s
# 66-69: temperatura de neumáticos interna (FL, FR, RL, RR) °C
# 70-73: temperatura de neumáticos media (FL, FR, RL, RR) °C
# 74-77: temperatura de neumáticos externa (FL, FR, RL, RR) °C
# 78: gear (-1=R, 0=N, 1-6=forward)
# 79: normalized position 0.0-1.0
# 80: steering angle rad

def read_shared_memory():
    """Lee shared memory de AC en Windows usando ctypes"""
    try:
        kernel32 = ctypes.windll.kernel32
        FILE_MAP_READ = 0x0004
        
        # Abrir shared memory
        h_map = kernel32.OpenFileMappingW(
            FILE_MAP_READ,
            False,
            SHM_NAME
        )
        
        if not h_map:
            return None
        
        # Mapear a memoria
        addr = kernel32.MapViewOfFile(
            h_map,
            FILE_MAP_READ,
            0, 0, 0
        )
        
        if not addr:
            kernel32.CloseHandle(h_map)
            return None
        
        # Leer datos
        data = ctypes.string_at(addr, SHM_SIZE)
        
        # Limpiar
        kernel32.UnmapViewOfFile(addr)
        kernel32.CloseHandle(h_map)
        
        return data
    except Exception as e:
        return None

def parse_ac_physics(data):
    """Parsea datos de física de AC desde shared memory"""
    try:
        if len(data) < SHM_SIZE:
            return None
        
        # Leer 81 floats
        values = struct.unpack('<81f', data)
        
        # Extraer valores según estructura de AC
        speed_kmh = values[57] if values[57] > 0 else abs(values[0]) * 3.6  # Velocidad km/h
        rpm = int(values[54]) if values[54] > 0 else 0  # RPM
        gear = int(values[78]) if -1 <= values[78] <= 6 else 0  # Gear
        throttle = max(0.0, min(1.0, values[59])) if values[59] >= 0 else 0.0  # Throttle
        brake = max(0.0, min(1.0, values[60])) if values[60] >= 0 else 0.0  # Brake
        clutch = max(0.0, min(1.0, values[61])) if values[61] >= 0 else 0.0  # Clutch
        
        # Temperatura del motor (usar aceite o agua, el que esté disponible)
        engine_temp = values[50] if values[50] > 0 else (values[51] if values[51] > 0 else 80.0)
        
        # Temperaturas de frenos (índices 42-45)
        brake_temp_fl = max(0.0, values[42]) if values[42] > 0 else 200.0
        brake_temp_fr = max(0.0, values[43]) if values[43] > 0 else 200.0
        brake_temp_rl = max(0.0, values[44]) if values[44] > 0 else 150.0
        brake_temp_rr = max(0.0, values[45]) if values[45] > 0 else 150.0
        
        # Slip de neumáticos (aproximado usando velocidad lateral/longitudinal)
        # AC no expone slip directamente, usamos velocidad lateral como aproximación
        lateral_speed = abs(values[64]) if len(values) > 64 else 0.0
        longitudinal_speed = abs(values[65]) if len(values) > 65 else 0.0
        
        # Calcular slip aproximado
        total_speed = (lateral_speed**2 + longitudinal_speed**2)**0.5
        slip_base = min(0.2, total_speed / max(1.0, speed_kmh / 3.6)) if speed_kmh > 5 else 0.0
        
        slip_fl = slip_base * (1.0 + abs(values[64]) * 0.1) if len(values) > 64 else 0.0
        slip_fr = slip_base * (1.0 + abs(values[64]) * 0.1) if len(values) > 64 else 0.0
        slip_rl = slip_base * (1.0 - abs(values[64]) * 0.1) if len(values) > 64 else 0.0
        slip_rr = slip_base * (1.0 - abs(values[64]) * 0.1) if len(values) > 64 else 0.0
        
        # Ángulo de dirección (índice 80)
        steering_angle = values[80] if len(values) > 80 else 0.0
        
        # Posición normalizada (índice 79)
        normalized_pos = max(0.0, min(1.0, values[79])) if len(values) > 79 and values[79] >= 0 else 0.0
        
        # Empaquetar según nuestro formato
        packet_data = struct.pack(
            PACKET_FORMAT,
            rpm, gear,
            speed_kmh, throttle, brake, clutch, engine_temp,
            brake_temp_fl, brake_temp_fr, brake_temp_rl, brake_temp_rr,
            slip_fl, slip_fr, slip_rl, slip_rr,
            steering_angle, normalized_pos
        )
        
        return packet_data
    except Exception as e:
        return None

def main():
    print("=" * 60)
    print("Assetto Corsa Telemetry - Shared Memory Reader")
    print("=" * 60)
    print(f"Shared Memory: {SHM_NAME}")
    print(f"Enviando a: {UDP_HOST}:{UDP_PORT}")
    print()
    print("INSTRUCCIONES:")
    print("1. Abre Assetto Corsa")
    print("2. Entra a una sesion (Practice, Race, etc.)")
    print("3. Este script leera los datos en tiempo real")
    print()
    print("Presiona Ctrl+C para detener")
    print("-" * 60)
    
    # Crear socket UDP
    try:
        udp_socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    except Exception as e:
        print(f"[ERROR] Error creando socket: {e}")
        return
    
    packet_count = 0
    error_count = 0
    last_data_time = time.time()
    
    try:
        while True:
            data = read_shared_memory()
            
            if data:
                packet_data = parse_ac_physics(data)
                
                if packet_data:
                    udp_socket.sendto(packet_data, (UDP_HOST, UDP_PORT))
                    packet_count += 1
                    last_data_time = time.time()
                    
                    if packet_count == 1:
                        print("[OK] Conectado a Assetto Corsa!")
                        print("     Leyendo datos en tiempo real...")
                    elif packet_count % 300 == 0:  # Cada 5 segundos a 60Hz
                        elapsed = time.time() - last_data_time
                        rate = 300 / elapsed if elapsed > 0 else 0
                        print(f"[{packet_count:05d}] Datos enviados - Tasa: {rate:.1f} Hz")
                else:
                    error_count += 1
                    if error_count == 1:
                        print("[ADVERTENCIA] Error parseando datos de shared memory")
            else:
                error_count += 1
                if error_count == 1:
                    print("[ESPERANDO] Assetto Corsa no esta corriendo o no hay sesion activa")
                    print("            Asegurate de estar en Practice/Race/Qualifying")
                elif error_count % 60 == 0:
                    print("[ESPERANDO] Esperando que AC cree shared memory...")
            
            time.sleep(0.016)  # ~60 Hz
            
    except KeyboardInterrupt:
        elapsed = time.time() - last_data_time if packet_count > 0 else 0
        print(f"\n\nDetenido.")
        print(f"Total paquetes enviados: {packet_count}")
        if packet_count > 0:
            print(f"Tiempo activo: {elapsed:.1f}s")
    finally:
        udp_socket.close()

if __name__ == "__main__":
    main()
