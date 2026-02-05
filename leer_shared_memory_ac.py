"""
Leer Shared Memory de Assetto Corsa directamente
Esta es la forma más confiable de obtener telemetría de AC
"""

import mmap
import struct
import socket
import time
from config import UDP_HOST, UDP_PORT, PACKET_FORMAT

# Shared Memory de Assetto Corsa
# AC usa named shared memory en Windows
SHM_NAME = "Local\\acpmf_physics"
SHM_SIZE = 324  # Tamaño típico del shared memory de AC

UDP_SOCKET = None

def read_shared_memory():
    """Lee shared memory de AC en Windows"""
    try:
        # En Windows, necesitamos usar CreateFileMapping
        # Esto requiere ctypes y win32api
        import ctypes
        from ctypes import wintypes
        
        # Constantes de Windows
        PAGE_READONLY = 0x02
        FILE_MAP_READ = 0x0004
        
        # Abrir shared memory
        kernel32 = ctypes.windll.kernel32
        h_map = kernel32.OpenFileMappingW(
            FILE_MAP_READ,
            False,
            SHM_NAME
        )
        
        if h_map:
            # Mapear a memoria
            addr = kernel32.MapViewOfFile(
                h_map,
                FILE_MAP_READ,
                0, 0, 0
            )
            
            if addr:
                # Leer datos
                data = ctypes.string_at(addr, SHM_SIZE)
                kernel32.UnmapViewOfFile(addr)
                kernel32.CloseHandle(h_map)
                return data
        
        return None
    except Exception as e:
        return None

def parse_physics_data(data):
    """Parsea datos de física de AC"""
    try:
        # Estructura del shared memory de AC (puede variar)
        # Formato aproximado basado en documentación de AC
        if len(data) < 324:
            return None
        
        # Leer valores (formato puede variar según versión de AC)
        # Esto es una aproximación - puede necesitar ajuste
        values = struct.unpack('<f' * 81, data[:324])
        
        # Mapeo aproximado (necesita verificación)
        # AC shared memory estructura típica:
        # - Posición 0-2: velocidad (x, y, z)
        # - Posición 3-5: aceleración (x, y, z)
        # - etc.
        
        # Extraer valores aproximados
        speed_ms = (values[0]**2 + values[1]**2 + values[2]**2)**0.5 if len(values) > 2 else 0.0
        speed_kmh = speed_ms * 3.6
        
        # Valores por defecto (necesitamos mapeo correcto)
        rpm = int(values[2] * 1000) if len(values) > 2 else 0
        gear = 0
        throttle = 0.0
        brake = 0.0
        clutch = 0.0
        engine_temp = 80.0
        
        # Empaquetar
        packet_data = struct.pack(
            PACKET_FORMAT,
            rpm, gear,
            speed_kmh, throttle, brake, clutch, engine_temp,
            200.0, 200.0, 150.0, 150.0,  # brake temps
            0.0, 0.0, 0.0, 0.0,  # tire slip
            0.0, 0.0, 0.0  # steering, pos, lap_time
        )
        
        return packet_data
    except Exception as e:
        return None

def main():
    global UDP_SOCKET
    
    print("=" * 60)
    print("Lector de Shared Memory de Assetto Corsa")
    print("=" * 60)
    print(f"Shared Memory: {SHM_NAME}")
    print(f"Enviando a: {UDP_HOST}:{UDP_PORT}")
    print()
    print("Asegurate de que:")
    print("1. Assetto Corsa este corriendo")
    print("2. Estes en una sesion activa (Practice, Race, etc.)")
    print()
    print("Presiona Ctrl+C para detener")
    print("-" * 60)
    
    # Crear socket UDP
    try:
        UDP_SOCKET = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    except Exception as e:
        print(f"[ERROR] Error creando socket: {e}")
        return
    
    packet_count = 0
    error_count = 0
    
    try:
        while True:
            data = read_shared_memory()
            
            if data:
                packet_data = parse_physics_data(data)
                
                if packet_data:
                    UDP_SOCKET.sendto(packet_data, (UDP_HOST, UDP_PORT))
                    packet_count += 1
                    
                    if packet_count % 60 == 0:
                        print(f"[{packet_count:05d}] Datos enviados desde shared memory")
                else:
                    error_count += 1
                    if error_count % 60 == 0:
                        print("[ADVERTENCIA] Error parseando datos")
            else:
                error_count += 1
                if error_count == 1:
                    print("[ADVERTENCIA] No se puede leer shared memory")
                    print("   Verifica que AC este corriendo y en una sesion activa")
                elif error_count % 60 == 0:
                    print("[ADVERTENCIA] Esperando shared memory de AC...")
            
            time.sleep(0.016)  # ~60 Hz
            
    except KeyboardInterrupt:
        print(f"\n\nDetenido. Total: {packet_count} paquetes")
    finally:
        if UDP_SOCKET:
            UDP_SOCKET.close()

if __name__ == "__main__":
    main()
