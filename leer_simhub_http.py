"""Leer datos de SimHub vía HTTP - Probando diferentes endpoints"""
import requests
import json
import socket
import struct
import time
from config import UDP_HOST, UDP_PORT, PACKET_FORMAT

# Probar diferentes puertos y endpoints
SIMHUB_PORTS = [8888, 9996, 8080]
SIMHUB_ENDPOINTS = [
    "/api/telemetry",
    "/api/data",
    "/telemetry",
    "/data",
    "/api",
    "/",
]

UDP_SOCKET = None

def convert_to_packet(data):
    """Convierte datos al formato de nuestro paquete"""
    try:
        rpm = int(data.get("Rpm", data.get("rpm", 0)))
        gear = int(data.get("Gear", data.get("gear", 0)))
        speed_kmh = float(data.get("SpeedKmh", data.get("speedKmh", data.get("speed", 0.0))))
        throttle = float(data.get("Throttle", data.get("throttle", 0.0)))
        brake = float(data.get("Brake", data.get("brake", 0.0)))
        clutch = float(data.get("Clutch", data.get("clutch", 0.0)))
        engine_temp = float(data.get("WaterTemp", data.get("waterTemp", data.get("engineTemp", 80.0))))
        
        brake_temp_fl = float(data.get("BrakeTempFL", data.get("brakeTempFL", 200.0)))
        brake_temp_fr = float(data.get("BrakeTempFR", data.get("brakeTempFR", 200.0)))
        brake_temp_rl = float(data.get("BrakeTempRL", data.get("brakeTempRL", 150.0)))
        brake_temp_rr = float(data.get("BrakeTempRR", data.get("brakeTempRR", 150.0)))
        
        slip_fl = abs(float(data.get("SlipAngleFL", data.get("slipAngleFL", 0.0))))
        slip_fr = abs(float(data.get("SlipAngleFR", data.get("slipAngleFR", 0.0))))
        slip_rl = abs(float(data.get("SlipAngleRL", data.get("slipAngleRL", 0.0))))
        slip_rr = abs(float(data.get("SlipAngleRR", data.get("slipAngleRR", 0.0))))
        
        steering_angle = float(data.get("SteerAngle", data.get("steerAngle", 0.0)))
        normalized_pos = float(data.get("NormalizedSplinePosition", data.get("normalizedSplinePosition", 0.0)))
        lap_time = float(data.get("CurrentLapTime", data.get("currentLapTime", 0.0)))
        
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
        return None

def find_simhub_endpoint():
    """Busca el endpoint correcto de SimHub"""
    print("Buscando endpoint de SimHub...")
    
    for port in SIMHUB_PORTS:
        for endpoint in SIMHUB_ENDPOINTS:
            url = f"http://127.0.0.1:{port}{endpoint}"
            try:
                response = requests.get(url, timeout=1.0)
                if response.status_code == 200:
                    try:
                        data = response.json()
                        if isinstance(data, dict) and len(data) > 0:
                            print(f"[OK] Encontrado: {url}")
                            return url
                    except:
                        pass
            except:
                pass
    
    return None

def main():
    global UDP_SOCKET
    
    print("=" * 60)
    print("SimHub HTTP Reader")
    print("=" * 60)
    
    # Buscar endpoint
    endpoint_url = find_simhub_endpoint()
    
    if not endpoint_url:
        print("[ERROR] No se encontro endpoint de SimHub")
        print("Verifica que:")
        print("1. SimHub este corriendo")
        print("2. Web Server este activo")
        print("3. Assetto Corsa este corriendo")
        return
    
    print(f"Leyendo de: {endpoint_url}")
    print(f"Enviando a: {UDP_HOST}:{UDP_PORT}")
    print()
    
    # Crear socket UDP
    try:
        UDP_SOCKET = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    except Exception as e:
        print(f"[ERROR] Error creando socket: {e}")
        return
    
    packet_count = 0
    
    try:
        while True:
            try:
                response = requests.get(endpoint_url, timeout=1.0)
                if response.status_code == 200:
                    data = response.json()
                    packet_data = convert_to_packet(data)
                    
                    if packet_data:
                        UDP_SOCKET.sendto(packet_data, (UDP_HOST, UDP_PORT))
                        packet_count += 1
                        
                        if packet_count % 60 == 0:
                            rpm = data.get("Rpm", data.get("rpm", 0))
                            speed = data.get("SpeedKmh", data.get("speedKmh", 0.0))
                            print(f"[{packet_count:05d}] Enviado - RPM: {rpm}, Speed: {speed:.1f} km/h")
            except Exception as e:
                if packet_count == 0:
                    print(f"[ERROR] {e}")
                time.sleep(1)
            
            time.sleep(0.016)  # ~60 Hz
            
    except KeyboardInterrupt:
        print(f"\n\nDetenido. Total: {packet_count} paquetes")
    finally:
        if UDP_SOCKET:
            UDP_SOCKET.close()

if __name__ == "__main__":
    try:
        import requests
    except ImportError:
        print("[ERROR] Instala requests: pip install requests")
        exit(1)
    
    main()
