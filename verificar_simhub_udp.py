"""Verificar si SimHub está enviando datos UDP"""
import socket
import time

UDP_PORT = 9996
UDP_HOST = "127.0.0.1"

print("=" * 60)
print("Verificando si SimHub envia datos UDP")
print("=" * 60)
print(f"Escuchando en: {UDP_HOST}:{UDP_PORT}")
print()
print("Asegurate de que:")
print("1. SimHub este corriendo")
print("2. Assetto Corsa este corriendo y en una sesion activa")
print("3. UDP Output o UDP Relay este configurado en SimHub")
print()
print("Presiona Ctrl+C para detener")
print("-" * 60)

sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
sock.bind((UDP_HOST, UDP_PORT))
sock.settimeout(1.0)

packet_count = 0

try:
    while True:
        try:
            data, addr = sock.recvfrom(4096)
            packet_count += 1
            print(f"[{packet_count:05d}] Paquete recibido de {addr}")
            print(f"      Tamaño: {len(data)} bytes")
            print(f"      Primeros 20 bytes: {data[:20]}")
        except socket.timeout:
            if packet_count == 0:
                print(".", end="", flush=True)
            continue
except KeyboardInterrupt:
    pass
finally:
    sock.close()
    print(f"\n\nTotal paquetes recibidos: {packet_count}")
    if packet_count == 0:
        print("\n[ADVERTENCIA] No se recibieron paquetes")
        print("   Verifica la configuracion de UDP en SimHub")
