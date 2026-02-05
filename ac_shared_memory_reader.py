"""
Lector de Shared Memory de Assetto Corsa
Alternativa si las apps Python no funcionan
"""

import mmap
import struct
import time
import socket
from pathlib import Path

# Shared Memory de Assetto Corsa
SHM_NAME = "Local\\acpmf_physics"
SHM_SIZE = 324  # Tamaño típico del shared memory de AC

UDP_IP = "127.0.0.1"
UDP_PORT = 9996

def read_shared_memory():
    """Intenta leer shared memory de Assetto Corsa"""
    try:
        # En Windows, shared memory se accede diferente
        # Assetto Corsa usa named shared memory
        shm = mmap.mmap(-1, SHM_SIZE, SHM_NAME, access=mmap.ACCESS_READ)
        return shm
    except Exception as e:
        return None

def parse_physics_data(data):
    """Parsea datos de física de AC desde shared memory"""
    # Formato aproximado del shared memory de AC
    # Esto puede variar según la versión
    try:
        # Estructura básica (necesita ajustarse según versión real)
        values = struct.unpack('<f' * 81, data[:324])  # 81 floats * 4 bytes
        
        # Mapeo aproximado (puede necesitar ajuste)
        packet_format = '<ii5f4f4fff'
        
        rpm = int(values[2] if len(values) > 2 else 0)
        gear = int(values[1] if len(values) > 1 else 0)
        speed_kmh = values[0] if len(values) > 0 else 0.0
        
        # Empaquetar según nuestro formato
        packet_data = struct.pack(
            packet_format,
            rpm, gear, speed_kmh,
            0.0, 0.0, 0.0,  # throttle, brake, clutch
            80.0,  # engine_temp
            200.0, 200.0, 150.0, 150.0,  # brake temps
            0.0, 0.0, 0.0, 0.0,  # tire slip
            0.0, 0.0, 0.0  # steering, pos, lap_time
        )
        
        return packet_data
    except:
        return None

def main():
    print("=" * 60)
    print("Assetto Corsa Shared Memory Reader")
    print("=" * 60)
    print("Intentando leer shared memory de Assetto Corsa...")
    print()
    
    # Crear socket UDP
    try:
        udp_socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    except Exception as e:
        print(f"Error creando socket: {e}")
        return
    
    packet_count = 0
    
    try:
        while True:
            shm = read_shared_memory()
            
            if shm:
                data = shm.read(SHM_SIZE)
                shm.seek(0)
                
                packet_data = parse_physics_data(data)
                
                if packet_data:
                    udp_socket.sendto(packet_data, (UDP_IP, UDP_PORT))
                    packet_count += 1
                    
                    if packet_count % 300 == 0:
                        print(f"[{packet_count:05d}] Datos enviados desde shared memory")
            else:
                if packet_count == 0:
                    print("Esperando que Assetto Corsa cree shared memory...")
                    print("(Asegúrate de estar en una sesión activa)")
                time.sleep(1)
            
            time.sleep(0.016)  # ~60 Hz
            
    except KeyboardInterrupt:
        print(f"\n\nDetenido. Total paquetes: {packet_count}")
    finally:
        if shm:
            shm.close()
        udp_socket.close()

if __name__ == "__main__":
    main()
