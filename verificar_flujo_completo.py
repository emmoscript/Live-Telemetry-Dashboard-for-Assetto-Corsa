"""Verificar el flujo completo: AC -> 20777 -> SimHub Relay -> 9996"""
import socket
import time

SOURCE_PORT = 20777  # Donde AC envía
TARGET_PORT = 9996    # Donde debería llegar

print("=" * 60)
print("Verificando Flujo Completo UDP")
print("=" * 60)
print()
print("PASO 1: Verificando si AC envia al puerto 20777")
print("-" * 60)

# Verificar puerto fuente (20777)
source_sock = None
source_count = 0

try:
    source_sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    source_sock.bind(("127.0.0.1", SOURCE_PORT))
    source_sock.settimeout(3.0)
    print(f"[OK] Escuchando en puerto {SOURCE_PORT} (donde AC envia)")
    print("     Esperando 5 segundos...")
    
    start_time = time.time()
    while time.time() - start_time < 5:
        try:
            data, addr = source_sock.recvfrom(4096)
            source_count += 1
            if source_count == 1:
                print(f"[OK] AC esta enviando datos al puerto {SOURCE_PORT}!")
                print(f"     Tamaño: {len(data)} bytes")
                print(f"     De: {addr}")
        except socket.timeout:
            continue
    
    if source_count == 0:
        print(f"[ERROR] No se recibieron datos en puerto {SOURCE_PORT}")
        print("        AC no esta enviando datos o la configuracion esta mal")
    
except OSError as e:
    if "10048" in str(e) or "10013" in str(e):
        print(f"[ERROR] Puerto {SOURCE_PORT} esta en uso")
        print("        Probablemente SimHub Relay lo esta usando (esto es bueno)")
        print("        SimHub Relay deberia estar escuchando en este puerto")
    else:
        print(f"[ERROR] {e}")
finally:
    if source_sock:
        source_sock.close()

print()
print("PASO 2: Verificando si llegan datos al puerto 9996")
print("-" * 60)

# Verificar puerto destino (9996)
target_sock = None
target_count = 0

try:
    target_sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    target_sock.bind(("127.0.0.1", TARGET_PORT))
    target_sock.settimeout(3.0)
    print(f"[OK] Escuchando en puerto {TARGET_PORT} (donde SimHub Relay deberia enviar)")
    print("     Esperando 5 segundos...")
    print()
    print("INSTRUCCIONES:")
    print("1. Asegurate de que SimHub Relay este configurado:")
    print("   - SOURCE UDP PORT: 20777")
    print("   - TARGET IP: 127.0.0.1")
    print("   - TARGET UDP PORT: 9996")
    print("2. En SimHub, presiona 'Launch game'")
    print("3. Entra a una sesion en AC y conduce")
    print()
    
    start_time = time.time()
    while time.time() - start_time < 5:
        try:
            data, addr = target_sock.recvfrom(4096)
            target_count += 1
            if target_count == 1:
                print(f"[OK] Datos recibidos en puerto {TARGET_PORT}!")
                print(f"     Tamaño: {len(data)} bytes")
                print(f"     De: {addr}")
                print(f"     Hex: {data[:20].hex()}")
        except socket.timeout:
            continue
    
    if target_count == 0:
        print(f"[ERROR] No se recibieron datos en puerto {TARGET_PORT}")
        print("        SimHub Relay no esta enviando datos")
        print("        Verifica la configuracion del relay")
    
except OSError as e:
    if "10048" in str(e) or "10013" in str(e):
        print(f"[ERROR] Puerto {TARGET_PORT} esta en uso")
        print("        Deten otros scripts que usen este puerto")
    else:
        print(f"[ERROR] {e}")
finally:
    if target_sock:
        target_sock.close()

print()
print("=" * 60)
print("RESUMEN")
print("=" * 60)
print(f"Paquetes recibidos en {SOURCE_PORT} (AC -> Relay): {source_count}")
print(f"Paquetes recibidos en {TARGET_PORT} (Relay -> Sistema): {target_count}")
print()

if source_count > 0 and target_count == 0:
    print("[PROBLEMA] AC envia datos pero SimHub Relay no los reenvia")
    print("           Verifica la configuracion de SimHub UDP Relay")
elif source_count == 0:
    print("[PROBLEMA] AC no esta enviando datos")
    print("           Verifica netkar_options.ini y reinicia AC")
elif target_count > 0:
    print("[OK] Flujo completo funcionando!")
else:
    print("[ERROR] No hay comunicacion en ningun punto")
