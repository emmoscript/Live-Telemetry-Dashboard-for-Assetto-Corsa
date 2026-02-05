"""Capturar TODOS los paquetes UDP para ver si hay diferentes tamaños/formats"""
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
print("Este script captura TODOS los paquetes, sin importar el tamano")
print("para ver si AC envia diferentes tipos de paquetes")
print()
print("Presiona Ctrl+C para detener")
print("-" * 60)

sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
sock.bind((UDP_HOST, UDP_PORT))
sock.settimeout(1.0)

packet_count = 0
sizes_seen = defaultdict(int)
unique_packets = {}  # tamaño -> primeros bytes

try:
    while True:
        try:
            data, addr = sock.recvfrom(65536)  # Buffer grande para cualquier tamaño
            packet_count += 1
            size = len(data)
            sizes_seen[size] += 1
            
            # Guardar ejemplo de cada tamaño único
            if size not in unique_packets:
                unique_packets[size] = data
                print(f"\n[NUEVO TAMAÑO] {size} bytes - Paquete #{packet_count}")
                print(f"      De: {addr}")
                print(f"      Hex (primeros 40): {data[:40].hex()}")
                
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
                        print(f"      Como formato esperado: RPM={values[0]}, Gear={values[1]}, Speed={values[2]}")
                    except:
                        pass
                elif size > 12:
                    print(f"      Tamaño mayor a 12 bytes - puede ser telemetria completa!")
                    # Intentar ver estructura
                    if size >= 68:
                        try:
                            # Intentar formato completo
                            values = struct.unpack('<ii5f4f4fff', data[:68])
                            print(f"      Primeros 68 bytes como formato esperado: RPM={values[0]}, Gear={values[1]}")
                        except:
                            pass
            elif packet_count % 100 == 0:
                print(f"[{packet_count:05d}] Tamaños vistos: {dict(sizes_seen)}")
                
        except socket.timeout:
            if packet_count == 0:
                print(".", end="", flush=True)
            continue
        except KeyboardInterrupt:
            break
            
except KeyboardInterrupt:
    pass
finally:
    sock.close()
    print(f"\n\n{'='*60}")
    print("RESUMEN")
    print("="*60)
    print(f"Total paquetes recibidos: {packet_count}")
    print(f"Tamaños diferentes encontrados: {len(sizes_seen)}")
    print()
    print("Distribucion de tamaños:")
    for size, count in sorted(sizes_seen.items()):
        print(f"  {size} bytes: {count} paquetes ({count*100/packet_count:.1f}%)")
    
    if len(sizes_seen) > 1:
        print("\n[OK] Se encontraron multiples tamaños de paquetes!")
        print("     Esto significa que AC puede estar enviando diferentes tipos de datos")
    elif 12 in sizes_seen:
        print("\n[ADVERTENCIA] Solo se encontraron paquetes de 12 bytes")
        print("             Estos son paquetes basicos/keepalive")
        print("             AC no esta enviando telemetria completa por UDP nativo")
