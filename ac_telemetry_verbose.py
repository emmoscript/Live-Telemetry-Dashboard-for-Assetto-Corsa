import ac
import acsys
import struct
import math
import os
import sys

app_window = None
frame_count = 0
data_path = None
log_count = 0

def acMain(ac_version):
    global app_window, data_path, log_count
    
    # Múltiples métodos de logging para asegurar que algo aparezca
    try:
        ac.log("=" * 60)
        ac.log("AC TELEMETRY VERBOSE: INICIANDO")
        ac.log("=" * 60)
        ac.log("Version: " + str(ac_version))
    except:
        pass
    
    # Intentar escribir a stdout también
    try:
        print("AC TELEMETRY: INICIANDO")
        sys.stdout.flush()
    except:
        pass
    
    # Ruta del archivo
    try:
        home = os.path.expanduser("~")
        data_path = os.path.join(home, "Documents", "Assetto Corsa", "telemetry_data.bin")
        ac.log("AC TELEMETRY: Ruta archivo = " + data_path)
    except Exception as e:
        ac.log("AC TELEMETRY: Error ruta = " + str(e))
        return "AC Telemetry"
    
    # Crear ventana
    try:
        app_window = ac.newApp("AC Telemetry")
        ac.setSize(app_window, 200, 50)
        ac.setPosition(app_window, 10, 10)
        ac.drawBorder(app_window, 0)
        ac.setBackgroundOpacity(app_window, 0.8)
        ac.log("AC TELEMETRY: Ventana creada")
        
        # Registrar callback
        ac.addRenderCallback(app_window, onFormRender)
        ac.log("AC TELEMETRY: Callback registrado")
        
        # Escribir archivo de prueba INMEDIATAMENTE
        try:
            packet_format = '<ii5f4f4fff'
            test_data = struct.pack(
                packet_format,
                0, 0,  # 2 int: rpm, gear
                0.0, 0.0, 0.0, 0.0, 0.0,  # 5 float: speed, throttle, brake, clutch, engine_temp
                200.0, 200.0, 150.0, 150.0,  # 4 float: brake temps
                0.0, 0.0, 0.0, 0.0,  # 4 float: tire slip
                0.0, 0.0, 0.0  # 3 float: steering, pos, lap_time
            )
            
            f = open(data_path, "wb")
            f.write(test_data)
            f.flush()
            f.close()
            ac.log("AC TELEMETRY: Archivo prueba escrito - " + str(len(test_data)) + " bytes")
        except Exception as e:
            ac.log("AC TELEMETRY: Error escritura prueba = " + str(e))
        
    except Exception as e:
        ac.log("AC TELEMETRY: Error ventana = " + str(e))
        return "AC Telemetry"
    
    ac.log("AC TELEMETRY: LISTO - Esperando callback")
    ac.log("=" * 60)
    return "AC Telemetry"

def onFormRender(deltaT):
    global frame_count, data_path, log_count
    
    frame_count = frame_count + 1
    log_count = log_count + 1
    
    # Log MUY frecuente al inicio para confirmar que se ejecuta
    if frame_count <= 10:
        ac.log("AC TELEMETRY: CALLBACK EJECUTANDO - Frame " + str(frame_count))
    elif frame_count == 50:
        ac.log("AC TELEMETRY: CALLBACK EJECUTANDO - Frame 50")
    elif frame_count == 100:
        ac.log("AC TELEMETRY: CALLBACK EJECUTANDO - Frame 100")
    elif frame_count % 300 == 0:
        ac.log("AC TELEMETRY: CALLBACK - Frame " + str(frame_count))
    
    try:
        car_id = 0
        
        try:
            rpm = ac.getCarState(car_id, acsys.CS.RPM)
        except:
            rpm = None
        
        if rpm is None or rpm < 0:
            rpm = 0
            gear = 0
            speed_kmh = 0.0
            throttle = 0.0
            brake = 0.0
            clutch = 0.0
        else:
            rpm = int(rpm)
            try:
                gear = int(ac.getCarState(car_id, acsys.CS.Gear))
                speed_kmh = float(ac.getCarState(car_id, acsys.CS.SpeedKMH))
                throttle = float(ac.getCarState(car_id, acsys.CS.Gas))
                brake = float(ac.getCarState(car_id, acsys.CS.Brake))
                clutch = float(ac.getCarState(car_id, acsys.CS.Clutch))
            except:
                gear = 0
                speed_kmh = 0.0
                throttle = 0.0
                brake = 0.0
                clutch = 0.0
        
        engine_temp = 80.0 + (rpm / 100.0) if rpm > 0 else 80.0
        brake_temp_fl = 200.0 + (brake * 300.0)
        brake_temp_fr = 200.0 + (brake * 300.0)
        brake_temp_rl = 150.0 + (brake * 250.0)
        brake_temp_rr = 150.0 + (brake * 250.0)
        
        slip_fl = 0.0
        slip_fr = 0.0
        slip_rl = 0.0
        slip_rr = 0.0
        
        try:
            slip_fl = abs(float(ac.getCarState(car_id, acsys.CS.SlipAngle, acsys.WHEELS.FL)))
            slip_fr = abs(float(ac.getCarState(car_id, acsys.CS.SlipAngle, acsys.WHEELS.FR)))
            slip_rl = abs(float(ac.getCarState(car_id, acsys.CS.SlipAngle, acsys.WHEELS.RL)))
            slip_rr = abs(float(ac.getCarState(car_id, acsys.CS.SlipAngle, acsys.WHEELS.RR)))
        except:
            pass
        
        try:
            steer = float(ac.getCarState(car_id, acsys.CS.Steer))
            steering_angle = steer * math.pi / 2.0
        except:
            steering_angle = 0.0
        
        try:
            normalized_pos = float(ac.getCarState(car_id, acsys.CS.NormalizedSplinePosition))
        except:
            normalized_pos = 0.0
        
        try:
            lap_time = float(ac.getCarState(car_id, acsys.CS.LapTime))
        except:
            lap_time = 0.0
        
        # Empaquetar
        packet_format = '<ii5f4f4fff'
        packet_data = struct.pack(
            packet_format,
            rpm, gear,  # 2 int
            speed_kmh, throttle, brake, clutch, engine_temp,  # 5 float
            brake_temp_fl, brake_temp_fr, brake_temp_rl, brake_temp_rr,  # 4 float
            slip_fl, slip_fr, slip_rl, slip_rr,  # 4 float
            steering_angle, normalized_pos, lap_time  # 3 float
        )
        
        # Escribir archivo
        if data_path:
            try:
                f = open(data_path, "wb")
                f.write(packet_data)
                f.flush()
                os.fsync(f.fileno())
                f.close()
                
                # Log cuando hay datos reales
                if rpm > 0 and frame_count % 300 == 0:
                    ac.log("AC TELEMETRY: DATOS - RPM=" + str(rpm) + ", Speed=" + str(int(speed_kmh)))
            except Exception as e:
                if frame_count % 300 == 0:
                    ac.log("AC TELEMETRY: Error escritura = " + str(e))
        
    except Exception as e:
        if frame_count <= 10 or frame_count % 300 == 0:
            ac.log("AC TELEMETRY: Exception = " + str(e))

def acShutdown():
    ac.log("AC TELEMETRY: DETENIENDO")
