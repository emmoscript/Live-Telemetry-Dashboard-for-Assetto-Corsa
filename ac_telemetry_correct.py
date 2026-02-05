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
    
    ac.log("=" * 50)
    ac.log("AC Telemetry CORRECT: START")
    ac.log("=" * 50)
    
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
        ac.drawBorder(app_window, 0)
        ac.setBackgroundOpacity(app_window, 0.8)
        ac.log("AC Telemetry: Window created")
        
        # Registrar callback
        ac.addRenderCallback(app_window, onFormRender)
        ac.log("AC Telemetry: Callback registered")
        
        # Escribir archivo de prueba INMEDIATAMENTE con formato explícito
        try:
            # Formato explícito: 2 int + 16 float
            packet_format = '<iiffffffffffffffff'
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
            ac.log("AC Telemetry: Test file written - Size: " + str(len(test_data)) + " bytes")
        except Exception as e:
            ac.log("AC Telemetry: Test write error = " + str(e))
        
    except Exception as e:
        ac.log("AC Telemetry: Window error = " + str(e))
        return "AC Telemetry"
    
    ac.log("AC Telemetry: Ready")
    ac.log("=" * 50)
    return "AC Telemetry"

def onFormRender(deltaT):
    global frame_count, data_path
    
    frame_count = frame_count + 1
    
    if frame_count % 300 == 0:
        ac.log("AC Telemetry: CALLBACK - Frame " + str(frame_count))
    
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
        
        # Empaquetar con formato explícito
        packet_format = '<iiffffffffffffffff'  # 2 int + 16 float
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
                
                if frame_count % 300 == 0:
                    ac.log("AC Telemetry: WRITTEN - RPM=" + str(rpm) + ", Speed=" + str(int(speed_kmh)))
            except Exception as e:
                if frame_count % 300 == 0:
                    ac.log("AC Telemetry: Write error = " + str(e))
        
    except Exception as e:
        if frame_count % 300 == 0:
            ac.log("AC Telemetry: Exception = " + str(e))

def acShutdown():
    ac.log("AC Telemetry: STOP")
