#!/usr/bin/env python3
"""
Comprueba conexión a Assetto Corsa: handshake + SUBSCRIBE_UPDATE + cuenta paquetes de telemetría.
Ejecutar con Assetto Corsa ABIERTO y en pista (conduciendo o en vuelta libre).
"""

import socket
import struct
import sys
import time

HOST = "127.0.0.1"
PORT = 9996
TIMEOUT_HANDSHAKE = 2
TIMEOUT_RECV = 0.2
RECV_LOOP_SEC = 5
SIZE_WITH_HEADER = 336   # 8 (id+size) + 328 payload
PAYLOAD_ONLY_SIZE = 328  # Tu AC envía solo esto, sin header
IDENTIFIER = ord("a")
PAYLOAD_SIZE = 328

def main():
    print("Comprobando conexión a Assetto Corsa en %s:%s" % (HOST, PORT))
    print("(Assetto Corsa abierto y en pista/conduciendo)\n")
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.settimeout(TIMEOUT_HANDSHAKE)

    # 1) Handshake
    payload = struct.pack("<iii", 1, 1, 0)
    sock.sendto(payload, (HOST, PORT))
    try:
        data, addr = sock.recvfrom(1024)
    except socket.timeout:
        print("  TIMEOUT en handshake. ¿AC abierto y en sesión?")
        sock.close()
        return 1
    print("  Handshake OK: %d bytes (coche/pista recibidos)" % len(data))

    # 2) SUBSCRIBE_UPDATE (igual que main.py)
    payload_sub = struct.pack("<iii", 1, 1, 1)
    sock.sendto(payload_sub, (HOST, PORT))
    print("  SUBSCRIBE_UPDATE enviado. Escuchando paquetes de telemetría durante %s s..." % RECV_LOOP_SEC)

    # 3) Recibir paquetes un rato (AC puede enviar 336 o solo 328 bytes)
    sock.settimeout(TIMEOUT_RECV)
    count_ok = 0
    other_sizes = {}
    start = time.time()
    while time.time() - start < RECV_LOOP_SEC:
        try:
            data, _ = sock.recvfrom(1024)
            n = len(data)
            if n == SIZE_WITH_HEADER and data[0] == IDENTIFIER and struct.unpack_from("<I", data, 4)[0] == PAYLOAD_SIZE:
                count_ok += 1
            elif n == PAYLOAD_ONLY_SIZE:
                count_ok += 1
            else:
                other_sizes[n] = other_sizes.get(n, 0) + 1
        except socket.timeout:
            continue
        except OSError as e:
            print("  Error recv: %s" % e)
            break
    sock.close()

    elapsed = time.time() - start
    print("  En %.1f s: %d paquetes de telemetría (336 o 328 bytes)" % (elapsed, count_ok))
    if other_sizes:
        print("  Otros tamaños: %s" % dict(other_sizes))
    if count_ok > 0:
        print("\n  Conexión y telemetría OK. Ejecuta python main.py para el dashboard.")
        return 0
    print("\n  No se contaron paquetes válidos (336 o 328 bytes).")
    print("  - El juego solo envía con el coche en marcha (ruedas/simulación activa).")
    print("  - Firewall/antivirus bloquea UDP entrante tras el handshake.")
    print("  - Versión de AC o configuración que no envía updates tras SUBSCRIBE.")
    return 1

if __name__ == "__main__":
    sys.exit(main())
