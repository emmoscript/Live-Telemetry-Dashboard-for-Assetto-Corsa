"""Verificar si SimHub Relay está recibiendo y reenviando datos"""
import socket
import time

# Escuchar en el puerto donde AC envía (20777)
SOURCE_PORT = 20777
TARGET_PORT = 9996

print("=" * 60)
print("Verificando SimHub UDP Relay")
print("=" * 60)
print(f"Escuchando en puerto {SOURCE_PORT} (donde AC envia)")
print(f"Si recibes datos aqui, SimHub Relay deberia reenviarlos a {TARGET_PORT}")
print()
print("Asegurate de que:")
print("1. Assetto Corsa este corriendo y en una sesion activa")
print("2. SimHub UDP Relay este configurado:")
print("   - SOURCE UDP PORT: 20777")
print("   - TARGET IP: 127.0.0.1")
print("   - TARGET UDP PORT: 9996")
print()
print("Presiona Ctrl+C para detener")
print("-" * 60)

sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
sock.bind(("127.0.0.1", SOURCE_PORT))
sock.settimeout(1.0)

packet_count = 0

try:
    while True:
        try:
            data, addr = sock.recvfrom(4096)
            packet_count += 1
            print(f"[{packet_count:05d}] Paquete recibido en puerto {SOURCE_PORT}")
            print(f"      De: {addr}")
            print(f"      Tamaño: {len(data)} bytes")
            if len(data) <= 20:
                print(f"      Hex: {data.hex()}")
            if packet_count >= 5:
                print("\n[OK] AC esta enviando datos al puerto 20777")
                print("     SimHub Relay deberia reenviarlos a 9996")
                break
        except socket.timeout:
            if packet_count == 0:
                print(".", end="", flush=True)
            continue
except KeyboardInterrupt:
    pass
finally:
    sock.close()
    print(f"\n\nTotal paquetes recibidos en puerto {SOURCE_PORT}: {packet_count}")
    if packet_count == 0:
        print("\n[ADVERTENCIA] No se recibieron paquetes en el puerto fuente")
        print("   Esto significa que AC no esta enviando datos a 20777")
        print("   O el relay de SimHub no esta configurado correctamente")
