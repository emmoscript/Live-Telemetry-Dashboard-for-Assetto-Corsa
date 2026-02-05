"""Script rápido para verificar si el simulador está enviando datos"""
import socket
import struct
import time

UDP_PORT = 9996
PACKET_SIZE = 68  # Formato '<ii5f4f4fff'

print("=" * 60)
print("Verificando Simulador")
print("=" * 60)
print(f"Escuchando en puerto {UDP_PORT}...")
print("Esperando paquetes de 68 bytes del simulador...")
print()

try:
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.bind(("127.0.0.1", UDP_PORT))
    sock.settimeout(2.0)
    
    packet_count = 0
    start_time = time.time()
    
    while time.time() - start_time < 5:
        try:
            data, addr = sock.recvfrom(65536)
            packet_count += 1
            
            if len(data) == PACKET_SIZE:
                values = struct.unpack('<ii5f4f4fff', data)
                print(f"[OK] Paquete #{packet_count} recibido: {len(data)} bytes")
                print(f"     RPM: {values[0]}, Speed: {values[2]:.1f} km/h, Gear: {values[1]}")
                if packet_count >= 3:
                    print("\n[OK] Simulador funcionando correctamente!")
                    break
            elif len(data) == 12:
                if packet_count == 1:
                    print(f"[INFO] Recibiendo paquetes de 12 bytes (keepalive de AC/SimHub)")
                    print(f"       Esto significa que el simulador NO está enviando datos")
            else:
                print(f"[INFO] Paquete de {len(data)} bytes recibido")
                
        except socket.timeout:
            if packet_count == 0:
                print(".", end="", flush=True)
            continue
    
    sock.close()
    
    if packet_count == 0:
        print("\n[ERROR] No se recibieron paquetes")
        print("        El simulador no está corriendo o no está enviando datos")
    elif packet_count > 0 and len(data) != PACKET_SIZE:
        print(f"\n[ADVERTENCIA] Se recibieron {packet_count} paquetes pero ninguno de 68 bytes")
        print("             El simulador no está enviando datos correctamente")
        
except OSError as e:
    if "10048" in str(e) or "10013" in str(e):
        print(f"[ERROR] Puerto {UDP_PORT} en uso")
        print("        Deten main.py o test_udp.py primero")
    else:
        print(f"[ERROR] {e}")
