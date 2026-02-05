"""Analizar el formato real del paquete UDP de Assetto Corsa"""
import socket
import struct

UDP_HOST = "127.0.0.1"
UDP_PORT = 9996

print("=" * 60)
print("Analizando formato de paquete UDP de Assetto Corsa")
print("=" * 60)
print(f"Escuchando en: {UDP_HOST}:{UDP_PORT}")
print()
print("Asegurate de que AC este corriendo y en una sesion activa")
print("Presiona Ctrl+C para detener")
print("-" * 60)

sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
sock.bind((UDP_HOST, UDP_PORT))
sock.settimeout(2.0)

packet_count = 0

try:
    while packet_count < 5:  # Analizar primeros 5 paquetes
        try:
            data, addr = sock.recvfrom(4096)
            packet_count += 1
            
            print(f"\n[Paquete {packet_count}]")
            print(f"Tamaño: {len(data)} bytes")
            print(f"De: {addr}")
            print(f"Bytes (hex): {data.hex()}")
            print(f"Bytes (raw): {data}")
            
            # Intentar diferentes formatos comunes de AC
            if len(data) == 12:
                print("\nProbando formato de 12 bytes...")
                
                # Formato común: 3 floats (12 bytes)
                try:
                    values = struct.unpack('<fff', data)
                    print(f"  3 floats: {values}")
                except:
                    pass
                
                # Formato: 1 int + 2 floats (12 bytes)
                try:
                    values = struct.unpack('<iff', data)
                    print(f"  1 int + 2 floats: {values}")
                except:
                    pass
                
                # Formato: 2 int + 1 float (12 bytes)
                try:
                    values = struct.unpack('<iif', data)
                    print(f"  2 int + 1 float: {values}")
                except:
                    pass
                
                # Formato: 1 int + 1 float (8 bytes) + padding
                try:
                    values = struct.unpack('<if', data[:8])
                    print(f"  1 int + 1 float (primeros 8): {values}")
                except:
                    pass
            
        except socket.timeout:
            print("Timeout - no se recibieron mas paquetes")
            break
        except KeyboardInterrupt:
            break
            
except KeyboardInterrupt:
    pass
finally:
    sock.close()
    print(f"\n\nTotal paquetes analizados: {packet_count}")
