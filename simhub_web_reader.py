"""
Alternativa: Leer datos de SimHub vía Web Server (puerto 8888)
Si UDP Output no está disponible en tu versión de SimHub
"""

import requests
import json
import socket
import struct
import time
from config import UDP_HOST, UDP_PORT, PACKET_FORMAT

SIMHUB_URL = "http://127.0.0.1:8888/api/data"
UDP_SOCKET = None

def convert_simhub_to_packet(data):
    """Convierte datos de SimHub al formato de nuestro paquete"""
    try:
        # Extraer datos de SimHub
        rpm = int(data.get("Rpm", 0))
        gear = int(data.get("Gear", 0))
        speed_kmh = float(data.get("SpeedKmh", 0.0))
        throttle = float(data.get("Throttle", 0.0))
        brake = float(data.get("Brake", 0.0))
        clutch = float(data.get("Clutch", 0.0))
        engine_temp = float(data.get("WaterTemp", 80.0))
        
        # Temperaturas de frenos (SimHub puede tener estos datos)
        brake_temp_fl = float(data.get("BrakeTempFL", 200.0))
        brake_temp_fr = float(data.get("BrakeTempFR", 200.0))
        brake_temp_rl = float(data.get("BrakeTempRL", 150.0))
        brake_temp_rr = float(data.get("BrakeTempRR", 150.0))
        
        # Slip de neumáticos
        slip_fl = abs(float(data.get("SlipAngleFL", 0.0)))
        slip_fr = abs(float(data.get("SlipAngleFR", 0.0)))
        slip_rl = abs(float(data.get("SlipAngleRL", 0.0)))
        slip_rr = abs(float(data.get("SlipAngleRR", 0.0)))
        
        # Steering
        steering_angle = float(data.get("SteerAngle", 0.0))
        normalized_pos = float(data.get("NormalizedSplinePosition", 0.0))
        lap_time = float(data.get("CurrentLapTime", 0.0))
        
        # Empaquetar
        packet_data = struct.pack(
            PACKET_FORMAT,
            rpm, gear,
            speed_kmh, throttle, brake, clutch, engine_temp,
            brake_temp_fl, brake_temp_fr, brake_temp_rl, brake_temp_rr,
            slip_fl, slip_fr, slip_rl, slip_rr,
            steering_angle, normalized_pos, lap_time
        )
        
        return packet_data
    except Exception as e:
        print(f"Error convirtiendo datos: {e}")
        return None

def main():
    global UDP_SOCKET
    
    print("=" * 60)
    print("SimHub Web Server Reader")
    print("=" * 60)
    print(f"Leyendo de: {SIMHUB_URL}")
    print(f"Enviando a: {UDP_HOST}:{UDP_PORT}")
    print()
    print("Asegúrate de que:")
    print("1. SimHub esté corriendo")
    print("2. Assetto Corsa esté corriendo y en una sesión activa")
    print("3. SimHub haya detectado AC")
    print()
    print("Presiona Ctrl+C para detener")
    print("-" * 60)
    
    # Crear socket UDP
    try:
        UDP_SOCKET = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    except Exception as e:
        print(f"Error creando socket UDP: {e}")
        return
    
    packet_count = 0
    error_count = 0
    
    try:
        while True:
            try:
                # Leer datos de SimHub
                response = requests.get(SIMHUB_URL, timeout=1.0)
                
                if response.status_code == 200:
                    data = response.json()
                    
                    # Convertir y enviar
                    packet_data = convert_simhub_to_packet(data)
                    
                    if packet_data:
                        UDP_SOCKET.sendto(packet_data, (UDP_HOST, UDP_PORT))
                        packet_count += 1
                        
                        if packet_count % 60 == 0:  # Cada segundo
                            rpm = data.get("Rpm", 0)
                            speed = data.get("SpeedKmh", 0.0)
                            print(f"[{packet_count:05d}] ✓ Enviado - RPM: {rpm}, Speed: {speed:.1f} km/h")
                else:
                    error_count += 1
                    if error_count % 60 == 0:
                        print(f"⚠ Error HTTP {response.status_code}")
                        
            except requests.exceptions.ConnectionError:
                error_count += 1
                if error_count == 1:
                    print("⚠ No se puede conectar a SimHub")
                    print("   Verifica que SimHub esté corriendo y el Web Server esté activo")
                elif error_count % 60 == 0:
                    print("⏳ Esperando conexión a SimHub...")
            except Exception as e:
                error_count += 1
                if error_count % 60 == 0:
                    print(f"⚠ Error: {e}")
            
            time.sleep(0.016)  # ~60 Hz
            
    except KeyboardInterrupt:
        print(f"\n\nDetenido. Total paquetes enviados: {packet_count}")
    finally:
        if UDP_SOCKET:
            UDP_SOCKET.close()

if __name__ == "__main__":
    try:
        import requests
    except ImportError:
        print("Error: Necesitas instalar 'requests'")
        print("Ejecuta: pip install requests")
        exit(1)
    
    main()
