import ac
import acsys
import struct
import math
import os

app_window = None
frame_count = 0
data_file = None
data_path = None

def acMain(ac_version):
    global app_window, data_file, data_path
    
    ac.log("AC Telemetry File Writer: Starting...")
    
    # Crear ruta para archivo de datos
    try:
        docs_path = os.path.join(os.path.expanduser("~"), "Documents", "Assetto Corsa", "telemetry_data.bin")
        data_path = docs_path
        ac.log("AC Telemetry: Data file path: " + data_path)
    except Exception as e:
        ac.log("AC Telemetry: Path error: " + str(e))
        return "AC Telemetry"
    
    # Crear ventana y callback
    try:
        app_window = ac.newApp("AC Telemetry")
        ac.setSize(app_window, 200, 50)
        ac.setPosition(app_window, 10, 10)
        ac.addRenderCallback(app_window, onFormRender)
        ac.log("AC Telemetry: App initialized")
    except Exception as e:
        ac.log("AC Telemetry: App init error: " + str(e))
        return "AC Telemetry"
    
    return "AC Telemetry"

def onFormRender(deltaT):
    global frame_count, data_path
    
    frame_count = frame_count + 1
    
    try:
        car_id = 0
        rpm = ac.getCarState(car_id, acsys.CS.RPM)
        
        if rpm is None or rpm < 0:
            return
        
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
        
        # Empaquetar datos
        packet_format = '<ii5f4f4fff'
        packet_data = struct.pack(
            packet_format,
            rpm, gear, speed_kmh, throttle, brake, clutch,
            engine_temp,
            brake_temp_fl, brake_temp_fr, brake_temp_rl, brake_temp_rr,
            slip_fl, slip_fr, slip_rl, slip_rr,
            steering_angle, normalized_pos, lap_time
        )
        
        # Escribir a archivo
        if data_path:
            try:
                with open(data_path, "wb") as f:
                    f.write(packet_data)
                    f.flush()
            except:
                pass
        
    except:
        pass

def acShutdown():
    ac.log("AC Telemetry: Shutting down")
