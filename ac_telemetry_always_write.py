import ac
import acsys
import struct
import math
import os

app_window = None
frame_count = 0
data_path = None

def acMain(ac_version):
    global app_window, data_path
    
    ac.log("AC Telemetry: START")
    
    # Ruta del archivo
    try:
        home = os.path.expanduser("~")
        data_path = os.path.join(home, "Documents", "Assetto Corsa", "telemetry_data.bin")
        ac.log("AC Telemetry: Path = " + data_path)
    except Exception as e:
        ac.log("AC Telemetry: Path error = " + str(e))
        return "AC Telemetry"
    
    # Crear ventana
    try:
        app_window = ac.newApp("AC Telemetry")
        ac.setSize(app_window, 200, 50)
        ac.setPosition(app_window, 10, 10)
        ac.addRenderCallback(app_window, onFormRender)
        ac.log("AC Telemetry: Ready - Callback registered")
    except Exception as e:
        ac.log("AC Telemetry: Error = " + str(e))
        return "AC Telemetry"
    
    return "AC Telemetry"

def onFormRender(deltaT):
    global frame_count, data_path
    
    frame_count = frame_count + 1
    
    # SIEMPRE log cada 600 frames para verificar que se ejecuta
    if frame_count % 600 == 0:
        ac.log("AC Telemetry: CALLBACK EXECUTING - Frame " + str(frame_count))
    
    # Intentar obtener RPM
    try:
        car_id = 0
        rpm = ac.getCarState(car_id, acsys.CS.RPM)
        
        if frame_count % 600 == 0:
            ac.log("AC Telemetry: RPM = " + str(rpm))
        
        # Si RPM es None o negativo, usar valores por defecto pero escribir igual
        if rpm is None or rpm < 0:
            if frame_count % 600 == 0:
                ac.log("AC Telemetry: Using default values (not in session)")
            rpm = 0
            gear = 0
            speed_kmh = 0.0
            throttle = 0.0
            brake = 0.0
            clutch = 0.0
        else:
            # Estamos en sesion activa
            if frame_count % 600 == 0:
                ac.log("AC Telemetry: IN SESSION - RPM=" + str(int(rpm)))
            
            rpm = int(rpm)
            gear = int(ac.getCarState(car_id, acsys.CS.Gear))
            speed_kmh = float(ac.getCarState(car_id, acsys.CS.SpeedKMH))
            throttle = float(ac.getCarState(car_id, acsys.CS.Gas))
            brake = float(ac.getCarState(car_id, acsys.CS.Brake))
            clutch = float(ac.getCarState(car_id, acsys.CS.Clutch))
        
        engine_temp = 80.0 + (rpm / 100.0) if rpm > 0 else 80.0
        brake_temp_fl = 200.0 + (brake * 300.0)
        brake_temp_fr = 200.0 + (brake * 300.0)
        brake_temp_rl = 150.0 + (brake * 250.0)
        brake_temp_rr = 150.0 + (brake * 250.0)
        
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
            rpm, gear, speed_kmh, throttle, brake, clutch,
            engine_temp,
            brake_temp_fl, brake_temp_fr, brake_temp_rl, brake_temp_rr,
            slip_fl, slip_fr, slip_rl, slip_rr,
            steering_angle, normalized_pos, lap_time
        )
        
        # SIEMPRE escribir archivo (incluso si no estamos en sesion)
        if data_path:
            try:
                f = open(data_path, "wb")
                f.write(packet_data)
                f.flush()
                os.fsync(f.fileno())
                f.close()
                
                if frame_count % 300 == 0:
                    ac.log("AC Telemetry: FILE WRITTEN - RPM=" + str(rpm) + ", Speed=" + str(int(speed_kmh)))
            except Exception as e:
                if frame_count % 600 == 0:
                    ac.log("AC Telemetry: Write ERROR = " + str(e))
        
    except Exception as e:
        if frame_count % 600 == 0:
            ac.log("AC Telemetry: Exception = " + str(e))

def acShutdown():
    ac.log("AC Telemetry: STOP")
