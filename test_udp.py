"""
Script de prueba para verificar la recepción de paquetes UDP de Assetto Corsa
Útil para diagnosticar problemas de conexión
"""

import socket
import struct
import time
from config import UDP_HOST, UDP_PORT, PACKET_SIZE, PACKET_FORMAT

def test_udp_reception():
    """Prueba la recepción de paquetes UDP"""
    print("=" * 60)
    print("Test de Recepción UDP - Assetto Corsa Telemetry")
    print("=" * 60)
    print(f"Escuchando en {UDP_HOST}:{UDP_PORT}")
    print(f"Tamaño esperado del paquete: {PACKET_SIZE} bytes")
    print(f"Formato: {PACKET_FORMAT}")
    print("\nEsperando paquetes... (Presiona Ctrl+C para detener)")
    print("-" * 60)
    
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        sock.setsockopt(socket.SOL_SOCKET, socket.SO_RCVBUF, 65536)
        sock.bind((UDP_HOST, UDP_PORT))
        sock.settimeout(1.0)
        
        packet_count = 0
        start_time = time.time()
        
        while True:
            try:
                data, addr = sock.recvfrom(PACKET_SIZE)
                packet_count += 1
                current_time = time.time()
                elapsed = current_time - start_time
                
                if len(data) == PACKET_SIZE:
                    # Intentar decodificar
                    try:
                        # Formato: 2 int + 16 float
                        values = struct.unpack(PACKET_FORMAT, data)
                        rpm = values[0]
                        gear = values[1]
                        speed = values[2]
                        
                        print(f"[{packet_count:05d}] ✓ Paquete recibido de {addr[0]}:{addr[1]}")
                        print(f"      RPM: {rpm}, Marcha: {gear}, Velocidad: {speed:.1f} km/h")
                        print(f"      Tasa: {packet_count/elapsed:.1f} paquetes/seg")
                    except struct.error as e:
                        print(f"[{packet_count:05d}] ✗ Error decodificando: {e}")
                else:
                    # Intentar parsear formato de 12 bytes
                    if len(data) == 12:
                        try:
                            values = struct.unpack('<iii', data)
                            # Mostrar siempre si los valores cambian
                            if last_values is None:
                                last_values = values
                                print(f"[{packet_count:05d}] Primer paquete: {values}")
                                print(f"      Hex: {data.hex()}")
                            elif values != last_values:
                                print(f"[{packet_count:05d}] ⚠ VALORES CAMBIARON: {values} (antes: {last_values})")
                                print(f"      Hex: {data.hex()}")
                                last_values = values
                            elif packet_count % 100 == 0:
                                print(f"[{packet_count:05d}] Paquete: {values} (sin cambios)")
                        except:
                            print(f"[{packet_count:05d}] ⚠ Tamaño: {len(data)} bytes (esperado {PACKET_SIZE})")
                    else:
                        print(f"[{packet_count:05d}] ⚠ Tamaño incorrecto: {len(data)} bytes (esperado {PACKET_SIZE})")
                    
            except socket.timeout:
                if packet_count == 0:
                    print(".", end="", flush=True)
                continue
                
    except OSError as e:
        print(f"\n✗ Error: {e}")
        print("\nPosibles soluciones:")
        print("  1. Verifica que el puerto no esté en uso")
        print("  2. En Linux, ejecuta con sudo o configura permisos:")
        print("     sudo setcap 'cap_net_bind_service=+ep' $(which python3)")
        print("  3. Verifica que Assetto Corsa esté configurado para enviar UDP")
        print("  4. Verifica la IP y puerto en config.py")
    except KeyboardInterrupt:
        print(f"\n\nTest detenido. Total paquetes recibidos: {packet_count}")
        if packet_count > 0:
            elapsed = time.time() - start_time
            print(f"Tasa promedio: {packet_count/elapsed:.2f} paquetes/segundo")
    finally:
        sock.close()

if __name__ == "__main__":
    test_udp_reception()
