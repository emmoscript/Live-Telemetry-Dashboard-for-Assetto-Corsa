"""Verificacion simple del relay"""
import socket
import struct
import time

print("=" * 60)
print("Verificacion Simple - SimHub UDP Relay")
print("=" * 60)
print()
print("Este script verificara si SimHub Relay esta enviando datos")
print("al puerto 9996")
print()
print("Asegurate de:")
print("1. SimHub Relay configurado (SOURCE: 20777, TARGET: 127.0.0.1:9996)")
print("2. SimHub: 'Launch game' presionado")
print("3. AC corriendo y en una sesion activa")
print()
print("Presiona Ctrl+C para detener")
print("-" * 60)

try:
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.bind(("127.0.0.1", 9996))
    sock.settimeout(1.0)
    
    print("\n[OK] Escuchando en puerto 9996...")
    print("Esperando datos de SimHub Relay...\n")
    
    packet_count = 0
    sizes = set()
    
    while True:
        try:
            data, addr = sock.recvfrom(65536)
            packet_count += 1
            size = len(data)
            sizes.add(size)
            
            if packet_count == 1:
                print(f"[OK] Primer paquete recibido!")
                print(f"     Tamaño: {size} bytes")
                print(f"     De: {addr}")
                print(f"     Hex: {data[:min(40, size)].hex()}")
            
            if packet_count <= 10:
                if size == 12:
                    try:
                        values = struct.unpack('<iii', data)
                        print(f"[{packet_count:05d}] {size} bytes: {values}")
                    except:
                        print(f"[{packet_count:05d}] {size} bytes")
                else:
                    print(f"[{packet_count:05d}] {size} bytes (diferente a 12!)")
            elif packet_count % 50 == 0:
                print(f"[{packet_count:05d}] Tamaños vistos: {sorted(sizes)}")
                
        except socket.timeout:
            if packet_count == 0:
                print(".", end="", flush=True)
            continue
        except KeyboardInterrupt:
            break
            
except OSError as e:
    if "10048" in str(e) or "10013" in str(e):
        print(f"\n[ERROR] Puerto 9996 esta en uso")
        print("        Deten otros scripts Python primero")
    else:
        print(f"\n[ERROR] {e}")
except KeyboardInterrupt:
    pass
finally:
    if 'sock' in locals():
        sock.close()
    print(f"\n\nTotal paquetes: {packet_count}")
    if sizes:
        print(f"Tamaños encontrados: {sorted(sizes)}")
    if packet_count == 0:
        print("\n[ADVERTENCIA] No se recibieron paquetes")
        print("             Verifica:")
        print("             1. SimHub Relay esta configurado correctamente")
        print("             2. Presionaste 'Launch game' en SimHub")
        print("             3. AC esta en una sesion activa (no solo en menu)")
