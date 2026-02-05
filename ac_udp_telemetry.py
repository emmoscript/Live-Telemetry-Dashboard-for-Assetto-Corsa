"""
App de Python para Assetto Corsa que envía telemetría UDP
Instalar: Copiar esta carpeta completa a:
D:\Steam Games\steamapps\common\assettocorsa\apps\python\ac_udp_telemetry\
"""

import ac
import acsys
import socket
import struct
import math

# Configuración UDP
UDP_IP = "127.0.0.1"
UDP_PORT = 9996

# Socket UDP
udp_socket = None

# Formato del paquete: '<ii5f4f4fff' = 68 bytes
# Estructura: 2 int32 + 5 float + 4 float (frenos) + 4 float (neumáticos) + 3 float
PACKET_FORMAT = '<ii5f4f4fff'

def acMain(ac_version):
    """Función principal llamada por Assetto Corsa al inicializar la app"""
    global udp_socket
    
    ac.log("=" * 50)
    ac.log("AC UDP Telemetry: Iniciando...")
    ac.log("=" * 50)
    
    try:
        # Crear socket UDP
        udp_socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        ac.log(f"AC UDP Telemetry: Socket UDP creado exitosamente")
        ac.log(f"AC UDP Telemetry: Enviando a {UDP_IP}:{UDP_PORT}")
    except Exception as e:
        ac.log(f"AC UDP Telemetry ERROR al crear socket: {e}")
        return "AC UDP Telemetry (ERROR)"
    
    # Crear ventana de la app (necesaria para el callback)
    app_window = ac.newApp("AC UDP Telemetry")
    ac.setSize(app_window, 200, 50)
    ac.setPosition(app_window, 10, 10)
    
    # Callback para enviar datos cada frame
    ac.addRenderCallback(app_window, onFormRender)
    
    ac.log("AC UDP Telemetry: App iniciada correctamente")
    ac.log("AC UDP Telemetry: Esperando datos del juego...")
    return "AC UDP Telemetry"

# Contador para debugging
frame_count = 0
last_log_frame = 0

def onFormRender(deltaT):
    """Se llama cada frame para enviar telemetría"""
    global udp_socket, frame_count, last_log_frame
    
    frame_count += 1
    
    if udp_socket is None:
        if frame_count % 300 == 0:  # Log cada 5 segundos aprox (60fps)
            ac.log("AC UDP Telemetry: Socket UDP es None!")
        return
    
    try:
        # Obtener datos del vehículo (ID 0 = jugador)
        car_id = 0
        
        # Verificar que estamos en una sesión activa
        try:
            rpm = ac.getCarState(car_id, acsys.CS.RPM)
            if rpm is None or rpm < 0:
                return  # No estamos en una sesión activa
        except:
            return  # Error obteniendo datos, probablemente no estamos en sesión
        
        # Obtener datos básicos usando acsys.CS
        rpm = int(rpm)
        gear = int(ac.getCarState(car_id, acsys.CS.Gear))
        speed_kmh = ac.getCarState(car_id, acsys.CS.SpeedKMH)
        throttle = ac.getCarState(car_id, acsys.CS.Gas)
        brake = ac.getCarState(car_id, acsys.CS.Brake)
        clutch = ac.getCarState(car_id, acsys.CS.Clutch)
        
        # Log cada 300 frames (cada ~5 segundos) para debugging
        if frame_count - last_log_frame >= 300:
            ac.log(f"AC UDP Telemetry: Enviando datos - RPM: {rpm}, Speed: {speed_kmh:.1f} km/h")
            last_log_frame = frame_count
        
        # Temperatura del motor (aproximación - AC no tiene directamente)
        # Usar temperatura de aceite o aproximar
        try:
            engine_temp = 80.0 + (rpm / 100.0)  # Aproximación
        except:
            engine_temp = 90.0
        
        # Temperaturas de frenos (aproximación - AC tiene datos limitados)
        # En AC real, necesitarías usar datos de física más avanzados
        brake_temp_fl = 200.0 + (brake * 300.0)
        brake_temp_fr = 200.0 + (brake * 300.0)
        brake_temp_rl = 150.0 + (brake * 250.0)
        brake_temp_rr = 150.0 + (brake * 250.0)
        
        # Slip de neumáticos
        try:
            slip_fl = abs(ac.getCarState(car_id, acsys.CS.SlipAngle, acsys.WHEELS.FL))
            slip_fr = abs(ac.getCarState(car_id, acsys.CS.SlipAngle, acsys.WHEELS.FR))
            slip_rl = abs(ac.getCarState(car_id, acsys.CS.SlipAngle, acsys.WHEELS.RL))
            slip_rr = abs(ac.getCarState(car_id, acsys.CS.SlipAngle, acsys.WHEELS.RR))
        except:
            # Fallback si no está disponible
            slip_fl = slip_fr = slip_rl = slip_rr = 0.0
        
        # Ángulo de dirección
        steer = ac.getCarState(car_id, acsys.CS.Steer)
        steering_angle = steer * math.pi / 2.0  # Convertir a radianes
        
        # Posición normalizada en el circuito
        normalized_pos = ac.getCarState(car_id, acsys.CS.NormalizedSplinePosition)
        
        # Tiempo de vuelta
        lap_time = ac.getCarState(car_id, acsys.CS.LapTime)
        
        # Empaquetar datos según formato esperado
        packet_data = struct.pack(
            PACKET_FORMAT,
            rpm,                                    # int32
            gear,                                   # int32
            float(speed_kmh),                      # float
            float(throttle),                       # float
            float(brake),                          # float
            float(clutch),                         # float
            float(engine_temp),                    # float
            float(brake_temp_fl),                  # float (FL)
            float(brake_temp_fr),                  # float (FR)
            float(brake_temp_rl),                  # float (RL)
            float(brake_temp_rr),                  # float (RR)
            float(slip_fl),                        # float (FL)
            float(slip_fr),                        # float (FR)
            float(slip_rl),                        # float (RL)
            float(slip_rr),                        # float (RR)
            float(steering_angle),                 # float
            float(normalized_pos),                 # float
            float(lap_time)                        # float
        )
        
        # Enviar por UDP
        udp_socket.sendto(packet_data, (UDP_IP, UDP_PORT))
        
    except Exception as e:
        # Log error pero no interrumpir el juego
        if frame_count % 300 == 0:  # No spamear logs
            ac.log(f"AC UDP Telemetry ERROR en render: {e}")
            import traceback
            ac.log(traceback.format_exc())

def acShutdown():
    """Llamado cuando se cierra la app"""
    global udp_socket
    if udp_socket:
        udp_socket.close()
        ac.log("AC UDP Telemetry: Socket cerrado")
