"""
Test para verificar si Assetto Corsa está enviando UDP nativo
Ejecuta esto mientras AC está corriendo en una sesión activa
"""

import socket
import struct
import time
from config import UDP_HOST, UDP_PORT, PACKET_SIZE, PACKET_FORMAT

def main():
    print("=" * 60)
    print("TEST UDP NATIVO DE ASSETTO CORSA")
    print("=" * 60)
    print(f"Escuchando en: {UDP_HOST}:{UDP_PORT}")
    print(f"Tamaño esperado: {PACKET_SIZE} bytes")
    print(f"Formato: {PACKET_FORMAT}")
    print()
    print("INSTRUCCIONES:")
    print("1. Asegúrate de que Assetto Corsa esté corriendo")
    print("2. Entra a una sesión (Practice, Race, etc.)")
    print("3. Sal a la pista y conduce")
    print("4. Si AC envía UDP nativo, verás paquetes aquí")
    print()
    print("Presiona Ctrl+C para detener")
    print("-" * 60)
    
    # Crear socket UDP
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        sock.bind((UDP_HOST, UDP_PORT))
        sock.settimeout(1.0)  # Timeout de 1 segundo
        print(f"✓ Socket creado y escuchando en {UDP_HOST}:{UDP_PORT}")
    except Exception as e:
        print(f"✗ Error creando socket: {e}")
        return
    
    packet_count = 0
    last_time = time.time()
    
    try:
        while True:
            try:
                data, addr = sock.recvfrom(4096)  # Buffer grande para cualquier tamaño
                packet_count += 1
                current_time = time.time()
                elapsed = current_time - last_time
                last_time = current_time
                
                print(f"\n[{packet_count:05d}] ✓ Paquete recibido de {addr}")
                print(f"      Tamaño: {len(data)} bytes")
                
                # Intentar decodificar con nuestro formato
                if len(data) == PACKET_SIZE:
                    try:
                        values = struct.unpack(PACKET_FORMAT, data)
                        rpm = values[0]
                        gear = values[1]
                        speed = values[2]
                        print(f"      RPM: {rpm}, Gear: {gear}, Speed: {speed:.1f} km/h")
                        print(f"      Tasa: {1.0/elapsed:.1f} paquetes/seg")
                    except Exception as e:
                        print(f"      ⚠ Error decodificando: {e}")
                        print(f"      Primeros 20 bytes: {data[:20]}")
                else:
                    print(f"      ⚠ Tamaño incorrecto (esperado {PACKET_SIZE}, recibido {len(data)})")
                    print(f"      Primeros 20 bytes: {data[:20]}")
                    print(f"      Esto puede ser UDP nativo de AC con formato diferente")
                    
            except socket.timeout:
                # No hay datos, mostrar mensaje cada 5 segundos
                if packet_count == 0:
                    print(".", end="", flush=True)
                continue
            except KeyboardInterrupt:
                break
                
    except KeyboardInterrupt:
        pass
    finally:
        sock.close()
        print(f"\n\nTotal paquetes recibidos: {packet_count}")
        if packet_count == 0:
            print("\n⚠ NO se recibieron paquetes")
            print("   Esto significa que:")
            print("   1. AC no está enviando UDP nativo")
            print("   2. O el puerto está bloqueado por firewall")
            print("   3. O la configuración UDP en AC no está activa")
            print("\n   SOLUCIÓN: Usa SimHub como bridge (ver SOLUCION_SIMHUB_BRIDGE.md)")

if __name__ == "__main__":
    main()
