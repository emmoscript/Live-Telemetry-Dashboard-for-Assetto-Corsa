"""
Bridge que lee datos del archivo y los envía por UDP
Versión con mejor diagnóstico
"""

import socket
import struct
import time
import os
from pathlib import Path

UDP_IP = "127.0.0.1"
UDP_PORT = 9996
DATA_FILE = Path.home() / "Documents" / "Assetto Corsa" / "telemetry_data.bin"
PACKET_SIZE = 68  # bytes

def main():
    print("=" * 60)
    print("File to UDP Bridge - Assetto Corsa Telemetry")
    print("=" * 60)
    print(f"Leyendo de: {DATA_FILE}")
    print(f"Enviando a: {UDP_IP}:{UDP_PORT}")
    print()
    
    # Verificar si el archivo existe
    if not DATA_FILE.exists():
        print(f"⚠ ADVERTENCIA: El archivo no existe: {DATA_FILE}")
        print("   Asegúrate de que:")
        print("   1. Assetto Corsa esté corriendo")
        print("   2. Estés en la pista conduciendo (no en el menú)")
        print("   3. La app 'AC Telemetry' esté activada en UI Modules")
        print()
        print("Esperando que se cree el archivo...")
        print("(Presiona Ctrl+C para detener)")
        print("-" * 60)
    else:
        file_size = DATA_FILE.stat().st_size
        print(f"✓ Archivo existe ({file_size} bytes)")
        print()
        print("Esperando datos... (Presiona Ctrl+C para detener)")
        print("-" * 60)
    
    # Crear socket UDP
    try:
        udp_socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    except Exception as e:
        print(f"✗ Error creando socket: {e}")
        return
    
    packet_count = 0
    last_mtime = 0
    last_size = 0
    check_count = 0
    last_data_hash = None
    
    try:
        while True:
            check_count += 1
            
            # Verificar si el archivo existe
            if DATA_FILE.exists():
                current_mtime = DATA_FILE.stat().st_mtime
                file_size = DATA_FILE.stat().st_size
                
                # Leer archivo si cambió tamaño, mtime, o cada 100 checks (1 segundo)
                should_read = (
                    current_mtime != last_mtime or 
                    file_size != last_size or 
                    check_count % 100 == 0  # Leer periódicamente incluso sin cambios
                )
                
                if should_read:
                    try:
                        # Leer datos del archivo (solo primeros 68 bytes)
                        with open(DATA_FILE, "rb") as f:
                            data = f.read(PACKET_SIZE)
                        
                        # Calcular hash del contenido para detectar cambios reales
                        data_hash = hash(data) if len(data) >= PACKET_SIZE else None
                        
                        if len(data) == PACKET_SIZE:
                            # Solo enviar si el contenido cambió o es la primera vez
                            if data_hash != last_data_hash or last_data_hash is None:
                                # Enviar por UDP
                                udp_socket.sendto(data, (UDP_IP, UDP_PORT))
                                packet_count += 1
                                last_data_hash = data_hash
                                
                                if packet_count % 300 == 0:
                                    # Decodificar para mostrar info
                                    try:
                                        values = struct.unpack('<ii5f4f4fff', data)
                                        rpm = values[0]
                                        speed = values[2]
                                        print(f"[{packet_count:05d}] ✓ Enviado - RPM: {rpm}, Speed: {speed:.1f} km/h")
                                    except Exception as e:
                                        print(f"[{packet_count:05d}] ✓ Paquetes enviados (decode error: {e})")
                            elif check_count % 1000 == 0:  # Cada 10 segundos mostrar estado
                                print(f"⏳ Archivo no cambió (último envío: {packet_count} paquetes)")
                            
                            last_mtime = current_mtime
                            last_size = file_size
                        elif len(data) > 0:
                            if check_count % 100 == 0:
                                print(f"⚠ Tamaño incorrecto: {len(data)} bytes (esperado {PACKET_SIZE})")
                    except Exception as e:
                        if check_count % 100 == 0:  # Log cada 1 segundo
                            print(f"⚠ Error leyendo archivo: {e}")
            else:
                # Archivo no existe - mostrar mensaje cada 5 segundos
                if check_count % 500 == 0:
                    print(f"⏳ Esperando archivo... (verifica que estés conduciendo en AC)")
            
            # Esperar un poco antes de verificar de nuevo
            time.sleep(0.01)  # 10ms = ~100 Hz
            
    except KeyboardInterrupt:
        print(f"\n\nBridge detenido. Total paquetes enviados: {packet_count}")
    finally:
        udp_socket.close()

if __name__ == "__main__":
    main()
