"""
App de Python para Assetto Corsa que envia telemetria UDP
Version compatible con Python 2.7 (usado por Assetto Corsa)
"""

import ac
import acsys
import socket
import struct
import math

# Configuracion UDP
UDP_IP = "127.0.0.1"
UDP_PORT = 9996

# Socket UDP
udp_socket = None
app_window = None
frame_count = 0
packet_count = 0
error_count = 0

# Formato del paquete: '<ii5f4f4fff' = 68 bytes
PACKET_FORMAT = '<ii5f4f4fff'

def acMain(ac_version):
    """Funcion principal llamada por Assetto Corsa al inicializar la app"""
    global udp_socket, app_window
    
    ac.log("============================================================")
    ac.log("AC UDP Telemetry: INICIANDO")
    ac.log("============================================================")
    ac.log("Version de AC: " + str(ac_version))
    
    # Crear socket UDP
    try:
        udp_socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        ac.log("[OK] Socket UDP creado")
    except Exception as e:
        ac.log("[ERROR] No se pudo crear socket: " + str(e))
        return "AC UDP Telemetry (ERROR)"
    
    # Crear ventana de la app (necesaria para el callback)
    try:
        app_window = ac.newApp("AC UDP Telemetry")
        ac.setSize(app_window, 200, 50)
        ac.setPosition(app_window, 10, 10)
        ac.log("[OK] Ventana de app creada")
    except Exception as e:
        ac.log("[ERROR] No se pudo crear ventana: " + str(e))
        return "AC UDP Telemetry (ERROR)"
    
    # Callback para enviar datos cada frame
    try:
        ac.addRenderCallback(app_window, onFormRender)
        ac.log("[OK] Callback de render registrado")
    except Exception as e:
        ac.log("[ERROR] No se pudo registrar callback: " + str(e))
        return "AC UDP Telemetry (ERROR)"
    
    ac.log("[OK] Configuracion: Enviando a " + UDP_IP + ":" + str(UDP_PORT))
    ac.log("[OK] App iniciada correctamente - Esperando sesion activa...")
    ac.log("============================================================")
    
    return "AC UDP Telemetry"

def onFormRender(deltaT):
    """Se llama cada frame para enviar telemetria"""
    global udp_socket, frame_count, packet_count, error_count
    
    frame_count = frame_count + 1
    
    # Verificar socket
    if udp_socket is None:
        if frame_count % 600 == 0:  # Log cada 10 segundos
            ac.log("[ERROR] Socket UDP es None!")
        return
    
    # Solo procesar si estamos en una sesion activa
    try:
        car_id = 0
        
        # Intentar obtener RPM - si falla, no estamos en sesion activa
        try:
            rpm_raw = ac.getCarState(car_id, acsys.CS.RPM)
            if rpm_raw is None:
                return  # No estamos en sesion activa
        except:
            return  # No estamos en sesion activa o hay error
        
        # Obtener todos los datos
        try:
            rpm = int(rpm_raw)
            gear = int(ac.getCarState(car_id, acsys.CS.Gear))
            speed_kmh = float(ac.getCarState(car_id, acsys.CS.SpeedKMH))
            throttle = float(ac.getCarState(car_id, acsys.CS.Gas))
            brake = float(ac.getCarState(car_id, acsys.CS.Brake))
            clutch = float(ac.getCarState(car_id, acsys.CS.Clutch))
            
            # Temperatura del motor (aproximacion)
            if rpm > 0:
                engine_temp = 80.0 + (rpm / 100.0)
            else:
                engine_temp = 80.0
            
            # Temperaturas de frenos (aproximacion)
            brake_temp_fl = 200.0 + (brake * 300.0)
            brake_temp_fr = 200.0 + (brake * 300.0)
            brake_temp_rl = 150.0 + (brake * 250.0)
            brake_temp_rr = 150.0 + (brake * 250.0)
            
            # Slip de neumaticos
            try:
                slip_fl = abs(float(ac.getCarState(car_id, acsys.CS.SlipAngle, acsys.WHEELS.FL)))
                slip_fr = abs(float(ac.getCarState(car_id, acsys.CS.SlipAngle, acsys.WHEELS.FR)))
                slip_rl = abs(float(ac.getCarState(car_id, acsys.CS.SlipAngle, acsys.WHEELS.RL)))
                slip_rr = abs(float(ac.getCarState(car_id, acsys.CS.SlipAngle, acsys.WHEELS.RR)))
            except:
                slip_fl = 0.0
                slip_fr = 0.0
                slip_rl = 0.0
                slip_rr = 0.0
            
            # Angulo de direccion
            try:
                steer = float(ac.getCarState(car_id, acsys.CS.Steer))
                steering_angle = steer * math.pi / 2.0
            except:
                steering_angle = 0.0
            
            # Posicion normalizada
            try:
                normalized_pos = float(ac.getCarState(car_id, acsys.CS.NormalizedSplinePosition))
            except:
                normalized_pos = 0.0
            
            # Tiempo de vuelta
            try:
                lap_time = float(ac.getCarState(car_id, acsys.CS.LapTime))
            except:
                lap_time = 0.0
            
            # Empaquetar datos
            try:
                packet_data = struct.pack(
                    PACKET_FORMAT,
                    rpm,
                    gear,
                    speed_kmh,
                    throttle,
                    brake,
                    clutch,
                    engine_temp,
                    brake_temp_fl,
                    brake_temp_fr,
                    brake_temp_rl,
                    brake_temp_rr,
                    slip_fl,
                    slip_fr,
                    slip_rl,
                    slip_rr,
                    steering_angle,
                    normalized_pos,
                    lap_time
                )
                
                # Enviar por UDP
                udp_socket.sendto(packet_data, (UDP_IP, UDP_PORT))
                packet_count = packet_count + 1
                
                # Log cada 300 frames (~5 segundos a 60fps)
                if packet_count % 300 == 0:
                    ac.log("[OK] Enviados " + str(packet_count) + " paquetes - RPM: " + str(rpm) + ", Speed: " + str(int(speed_kmh)) + " km/h")
                
            except struct.error as e:
                error_count = error_count + 1
                if error_count % 300 == 0:
                    ac.log("[ERROR] Error empaquetando datos: " + str(e))
            except socket.error as e:
                error_count = error_count + 1
                if error_count % 300 == 0:
                    ac.log("[ERROR] Error enviando UDP: " + str(e))
            except Exception as e:
                error_count = error_count + 1
                if error_count % 300 == 0:
                    ac.log("[ERROR] Error inesperado: " + str(e))
                
        except Exception as e:
            error_count = error_count + 1
            if error_count % 300 == 0:
                ac.log("[ERROR] Error obteniendo datos: " + str(e))
    
    except Exception as e:
        error_count = error_count + 1
        if error_count % 300 == 0:
            ac.log("[ERROR] Error general en render: " + str(e))

def acShutdown():
    """Llamado cuando se cierra la app"""
    global udp_socket, packet_count, error_count
    
    ac.log("============================================================")
    ac.log("AC UDP Telemetry: CERRANDO")
    ac.log("Paquetes enviados: " + str(packet_count))
    ac.log("Errores: " + str(error_count))
    ac.log("============================================================")
    
    if udp_socket:
        try:
            udp_socket.close()
            ac.log("[OK] Socket UDP cerrado")
        except:
            pass
