"""Capturar TODOS los paquetes UDP - Version mejorada"""
import socket
import struct
import time
from collections import defaultdict

UDP_HOST = "127.0.0.1"
UDP_PORT = 9996

print("=" * 60)
print("Capturando TODOS los paquetes UDP")
print("=" * 60)
print(f"Escuchando en: {UDP_HOST}:{UDP_PORT}")
print()
print("INSTRUCCIONES:")
print("1. Asegurate de que test_udp.py NO este corriendo")
print("2. Abre Assetto Corsa")
print("3. En SimHub, presiona 'Launch game'")
print("4. Entra a una sesion y conduce")
print()
print("Presiona Ctrl+C para detener")
print("-" * 60)

packet_count = 0
sizes_seen = defaultdict(int)
unique_packets = {}  # tamaño -> primeros bytes
start_time = time.time()

try:
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    sock.bind((UDP_HOST, UDP_PORT))
    sock.settimeout(2.0)
    
    print("\nEsperando paquetes...")
    
    while True:
        try:
            data, addr = sock.recvfrom(65536)  # Buffer grande
            packet_count += 1
            size = len(data)
            sizes_seen[size] += 1
            
            # Guardar ejemplo de cada tamaño único
            if size not in unique_packets:
                unique_packets[size] = data
                print(f"\n[NUEVO TAMAÑO #{len(unique_packets)}] {size} bytes - Paquete #{packet_count}")
                print(f"      De: {addr}")
                print(f"      Hex (primeros 40): {data[:min(40, size)].hex()}")
                
                # Intentar diferentes formatos según el tamaño
                if size == 12:
                    try:
                        values = struct.unpack('<iii', data)
                        print(f"      Como 3 int32: {values}")
                    except:
                        pass
                elif size == 68:
                    try:
                        values = struct.unpack('<ii5f4f4fff', data)
                        print(f"      [OK] Formato completo detectado!")
                        print(f"      RPM={values[0]}, Gear={values[1]}, Speed={values[2]:.1f} km/h")
                    except:
                        pass
                elif size > 12 and size < 68:
                    print(f"      Tamaño intermedio - analizando...")
                    # Mostrar estructura
                    print(f"      Primeros valores como int32: {struct.unpack('<i' * (size//4), data[:size//4*4])}")
                elif size > 68:
                    print(f"      [OK] Tamaño mayor a 68 bytes - puede ser telemetria completa!")
                    # Intentar ver estructura
                    try:
                        values = struct.unpack('<ii5f4f4fff', data[:68])
                        print(f"      Primeros 68 bytes: RPM={values[0]}, Gear={values[1]}, Speed={values[2]:.1f}")
                    except:
                        pass
            elif packet_count % 50 == 0:
                elapsed = time.time() - start_time
                rate = packet_count / elapsed if elapsed > 0 else 0
                print(f"[{packet_count:05d}] Tasa: {rate:.1f} pkt/s | Tamaños: {dict(sizes_seen)}")
                
        except socket.timeout:
            if packet_count == 0:
                print(".", end="", flush=True)
            else:
                # Si ya recibimos paquetes pero ahora timeout, mostrar resumen
                elapsed = time.time() - start_time
                if elapsed > 5:  # Después de 5 segundos sin paquetes
                    print(f"\n[PAUSA] Sin paquetes por 2 segundos...")
                    print(f"       Total hasta ahora: {packet_count} paquetes")
            continue
        except KeyboardInterrupt:
            break
            
except OSError as e:
    if "10048" in str(e) or "Address already in use" in str(e):
        print(f"\n[ERROR] Puerto {UDP_PORT} ya esta en uso")
        print("        Deten test_udp.py u otro proceso que use el puerto")
    else:
        print(f"\n[ERROR] {e}")
except KeyboardInterrupt:
    pass
finally:
    if 'sock' in locals():
        sock.close()
    
    print(f"\n\n{'='*60}")
    print("RESUMEN FINAL")
    print("="*60)
    print(f"Total paquetes recibidos: {packet_count}")
    print(f"Tamaños diferentes encontrados: {len(sizes_seen)}")
    print()
    if sizes_seen:
        print("Distribucion de tamaños:")
        for size, count in sorted(sizes_seen.items()):
            percentage = (count * 100 / packet_count) if packet_count > 0 else 0
            print(f"  {size} bytes: {count} paquetes ({percentage:.1f}%)")
        
        if len(sizes_seen) > 1:
            print("\n[OK] Se encontraron multiples tamaños de paquetes!")
            print("     AC puede estar enviando diferentes tipos de datos")
        elif 12 in sizes_seen and len(sizes_seen) == 1:
            print("\n[ADVERTENCIA] Solo se encontraron paquetes de 12 bytes")
            print("             Estos son paquetes basicos/keepalive")
            print("             AC no esta enviando telemetria completa por UDP nativo")
            print("\nSOLUCION: El sistema funcionara con valores por defecto")
            print("          para probar la arquitectura (parser, rules, dashboard)")
    else:
        print("[ERROR] No se recibieron paquetes")
        print("        Verifica que:")
        print("        1. AC este corriendo y en una sesion activa")
        print("        2. SimHub Relay este configurado correctamente")
        print("        3. Presionaste 'Launch game' en SimHub")
