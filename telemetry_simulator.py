"""
Generador de telemetría simulada para probar el sistema
Útil cuando AC no envía telemetría completa por UDP
"""

import socket
import struct
import time
import math
import random
from config import UDP_HOST, UDP_PORT, PACKET_FORMAT

def generate_simulated_telemetry():
    """Genera datos de telemetría simulados pero realistas"""
    t = time.time()
    
    # Simular RPM (varía entre 1000 y 8000)
    rpm = int(2000 + 5000 * (0.5 + 0.5 * math.sin(t * 0.5)))
    
    # Simular gear (cambia según RPM)
    if rpm < 3000:
        gear = 1
    elif rpm < 4000:
        gear = 2
    elif rpm < 5000:
        gear = 3
    elif rpm < 6000:
        gear = 4
    else:
        gear = 5
    
    # Simular velocidad (relacionada con RPM y gear)
    speed_kmh = (rpm / 100.0) * (gear * 0.3)
    
    # Simular throttle (varía)
    throttle = 0.3 + 0.4 * (0.5 + 0.5 * math.sin(t * 0.3))
    
    # Simular brake (opuesto a throttle)
    brake = max(0.0, 0.5 - throttle)
    
    # Simular clutch
    clutch = 0.1 if gear == 0 else 0.0
    
    # Simular temperatura del motor
    engine_temp = 80.0 + (rpm / 200.0)
    
    # Simular temperaturas de frenos (aumentan con brake)
    brake_temp_base = 200.0
    brake_temp_fl = brake_temp_base + (brake * 200.0)
    brake_temp_fr = brake_temp_base + (brake * 200.0)
    brake_temp_rl = brake_temp_base - 50.0 + (brake * 150.0)
    brake_temp_rr = brake_temp_base - 50.0 + (brake * 150.0)
    
    # Simular slip de neumáticos (ligeramente)
    slip_fl = abs(0.1 * math.sin(t * 0.7))
    slip_fr = abs(0.1 * math.sin(t * 0.8))
    slip_rl = abs(0.05 * math.sin(t * 0.6))
    slip_rr = abs(0.05 * math.sin(t * 0.65))
    
    # Simular ángulo de dirección
    steering_angle = 0.2 * math.sin(t * 0.4)
    
    # Simular posición normalizada (0.0 a 1.0)
    normalized_pos = (math.sin(t * 0.1) + 1.0) / 2.0
    
    # Simular tiempo de vuelta (aumenta)
    lap_time = t % 120.0  # Vuelta de ~2 minutos
    
    # Formato: '<ii5f4f4fff' = 17 valores (NO 18!)
    # 2 int: rpm, gear
    # 5 float: speed_kmh, throttle, brake, clutch, engine_temp
    # 4 float: brake_temp (FL, FR, RL, RR)
    # 4 float: tire_slip (FL, FR, RL, RR)
    # 2 float: steering_angle, normalized_pos (lap_time se omite para tener 17 valores)
    return (rpm, gear, speed_kmh, throttle, brake, clutch, engine_temp,
            brake_temp_fl, brake_temp_fr, brake_temp_rl, brake_temp_rr,
            slip_fl, slip_fr, slip_rl, slip_rr,
            steering_angle, normalized_pos)

def main():
    print("=" * 60)
    print("Generador de Telemetria Simulada")
    print("=" * 60)
    print(f"Enviando a: {UDP_HOST}:{UDP_PORT}")
    print()
    print("Este generador crea datos simulados pero realistas")
    print("para probar el sistema completo")
    print()
    print("Presiona Ctrl+C para detener")
    print("-" * 60)
    
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    except Exception as e:
        print(f"[ERROR] Error creando socket: {e}")
        return
    
    packet_count = 0
    start_time = time.time()
    
    try:
        while True:
            # Generar datos simulados
            values = generate_simulated_telemetry()
            
            # Empaquetar
            packet_data = struct.pack(PACKET_FORMAT, *values)
            
            # Enviar
            sock.sendto(packet_data, (UDP_HOST, UDP_PORT))
            packet_count += 1
            
            if packet_count % 60 == 0:  # Cada segundo
                elapsed = time.time() - start_time
                rate = packet_count / elapsed
                print(f"[{packet_count:05d}] Enviado - RPM: {values[0]}, Speed: {values[2]:.1f} km/h, Gear: {values[1]} | Tasa: {rate:.1f} pkt/s")
            
            time.sleep(0.016)  # ~60 Hz
            
    except KeyboardInterrupt:
        elapsed = time.time() - start_time
        print(f"\n\nDetenido. Total: {packet_count} paquetes en {elapsed:.1f}s")
        print(f"Tasa promedio: {packet_count/elapsed:.1f} paquetes/segundo")
    finally:
        sock.close()

if __name__ == "__main__":
    main()
