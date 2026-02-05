"""Script para verificar y liberar el puerto 9996"""
import socket

UDP_PORT = 9996

print("=" * 60)
print("Verificando puerto 9996")
print("=" * 60)

# Intentar crear socket para ver si está disponible
try:
    test_sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    test_sock.bind(("127.0.0.1", UDP_PORT))
    test_sock.close()
    print(f"[OK] Puerto {UDP_PORT} esta disponible")
except OSError as e:
    if "10048" in str(e) or "10013" in str(e) or "Address already in use" in str(e):
        print(f"[ERROR] Puerto {UDP_PORT} esta en uso")
        print()
        print("SOLUCION:")
        print("1. Deten test_udp.py u otro script Python que use el puerto")
        print("2. O usa otro puerto cambiando UDP_PORT en config.py")
        print()
        print("Para ver que proceso usa el puerto:")
        print("   netstat -ano | findstr :9996")
    else:
        print(f"[ERROR] {e}")
