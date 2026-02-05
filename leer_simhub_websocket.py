"""Leer datos de SimHub vía WebSocket"""
import socket
import struct
import json
import time
from config import UDP_HOST, UDP_PORT, PACKET_FORMAT

# SimHub probablemente usa Socket.IO sobre WebSocket
# O WebSocket estándar en un puerto diferente

UDP_SOCKET = None

def convert_to_packet(data):
    """Convierte datos al formato de nuestro paquete"""
    try:
        # SimHub puede usar diferentes nombres de campos
        rpm = int(data.get("Rpm", data.get("rpm", data.get("RPM", 0))))
        gear = int(data.get("Gear", data.get("gear", data.get("GEAR", 0))))
        speed_kmh = float(data.get("SpeedKmh", data.get("speedKmh", data.get("Speed", data.get("speed", 0.0)))))
        throttle = float(data.get("Throttle", data.get("throttle", 0.0)))
        brake = float(data.get("Brake", data.get("brake", 0.0)))
        clutch = float(data.get("Clutch", data.get("clutch", 0.0)))
        engine_temp = float(data.get("WaterTemp", data.get("waterTemp", data.get("EngineTemp", 80.0))))
        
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

def try_socketio():
    """Intentar conectar vía Socket.IO"""
    try:
        import socketio
        
        sio = socketio.Client()
        
        @sio.on('connect')
        def on_connect():
            print("[OK] Conectado a SimHub vía Socket.IO")
        
        @sio.on('telemetry')
        def on_telemetry(data):
            global UDP_SOCKET
            packet_data = convert_to_packet(data)
            if packet_data and UDP_SOCKET:
                UDP_SOCKET.sendto(packet_data, (UDP_HOST, UDP_PORT))
        
        @sio.on('data')
        def on_data(data):
            global UDP_SOCKET
            packet_data = convert_to_packet(data)
            if packet_data and UDP_SOCKET:
                UDP_SOCKET.sendto(packet_data, (UDP_HOST, UDP_PORT))
        
        # Intentar conectar
        sio.connect('http://127.0.0.1:8888')
        sio.wait()
        
    except ImportError:
        print("[ERROR] Necesitas instalar python-socketio")
        print("Ejecuta: pip install python-socketio")
        return False
    except Exception as e:
        print(f"[ERROR] Error con Socket.IO: {e}")
        return False

def main():
    global UDP_SOCKET
    
    print("=" * 60)
    print("SimHub WebSocket/Socket.IO Reader")
    print("=" * 60)
    print("Intentando conectar a SimHub...")
    print()
    
    # Crear socket UDP
    try:
        UDP_SOCKET = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    except Exception as e:
        print(f"[ERROR] Error creando socket UDP: {e}")
        return
    
    # Intentar Socket.IO
    print("Probando Socket.IO...")
    if try_socketio():
        print("[OK] Conectado y recibiendo datos")
    else:
        print("[ADVERTENCIA] Socket.IO no funciono")
        print()
        print("SimHub puede usar:")
        print("1. WebSocket en puerto diferente")
        print("2. Un formato de API diferente")
        print("3. Requerir configuracion adicional")
        print()
        print("SOLUCION: Busca en SimHub Settings -> Plugins")
        print("   si hay 'UDP Output' que envie datos directamente por UDP")

if __name__ == "__main__":
    main()
