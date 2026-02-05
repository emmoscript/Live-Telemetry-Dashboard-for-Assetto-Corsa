import ac
import acsys
import os

app_window = None
frame_count = 0

def acMain(ac_version):
    global app_window
    
    ac.log("=" * 50)
    ac.log("AC Telemetry TEST: START")
    ac.log("=" * 50)
    
    # Intentar escribir archivo de prueba INMEDIATAMENTE
    try:
        home = os.path.expanduser("~")
        test_file = os.path.join(home, "Documents", "Assetto Corsa", "test_write.txt")
        ac.log("AC Telemetry: Testing write to: " + test_file)
        
        f = open(test_file, "w")
        f.write("TEST - App is running\n")
        f.close()
        ac.log("AC Telemetry: Test file written successfully")
    except Exception as e:
        ac.log("AC Telemetry: Test write FAILED: " + str(e))
    
    # Crear ventana
    try:
        app_window = ac.newApp("AC Telemetry Test")
        ac.setSize(app_window, 200, 50)
        ac.setPosition(app_window, 10, 10)
        ac.addRenderCallback(app_window, onFormRender)
        ac.log("AC Telemetry: Window created, callback registered")
    except Exception as e:
        ac.log("AC Telemetry: Window error: " + str(e))
        return "AC Telemetry Test"
    
    ac.log("AC Telemetry: Initialization complete")
    ac.log("=" * 50)
    return "AC Telemetry Test"

def onFormRender(deltaT):
    global frame_count
    
    frame_count = frame_count + 1
    
    # Log cada 300 frames
    if frame_count % 300 == 0:
        ac.log("AC Telemetry: CALLBACK RUNNING - Frame: " + str(frame_count))
        
        # Intentar escribir archivo cada 300 frames
        try:
            import struct
            import math
            
            home = os.path.expanduser("~")
            data_file = os.path.join(home, "Documents", "Assetto Corsa", "telemetry_data.bin")
            
            # Obtener datos (o usar defaults)
            try:
                car_id = 0
                rpm = ac.getCarState(car_id, acsys.CS.RPM)
                if rpm is None or rpm < 0:
                    rpm = 0
                    gear = 0
                    speed_kmh = 0.0
                    throttle = 0.0
                    brake = 0.0
                    clutch = 0.0
                else:
                    rpm = int(rpm)
                    gear = int(ac.getCarState(car_id, acsys.CS.Gear))
                    speed_kmh = float(ac.getCarState(car_id, acsys.CS.SpeedKMH))
                    throttle = float(ac.getCarState(car_id, acsys.CS.Gas))
                    brake = float(ac.getCarState(car_id, acsys.CS.Brake))
                    clutch = float(ac.getCarState(car_id, acsys.CS.Clutch))
            except:
                rpm = 0
                gear = 0
                speed_kmh = 0.0
                throttle = 0.0
                brake = 0.0
                clutch = 0.0
            
            engine_temp = 80.0
            brake_temp_fl = 200.0
            brake_temp_fr = 200.0
            brake_temp_rl = 150.0
            brake_temp_rr = 150.0
            slip_fl = 0.0
            slip_fr = 0.0
            slip_rl = 0.0
            slip_rr = 0.0
            steering_angle = 0.0
            normalized_pos = 0.0
            lap_time = 0.0
            
            packet_format = '<ii5f4f4fff'
            packet_data = struct.pack(
                packet_format,
                rpm, gear, speed_kmh, throttle, brake, clutch,
                engine_temp,
                brake_temp_fl, brake_temp_fr, brake_temp_rl, brake_temp_rr,
                slip_fl, slip_fr, slip_rl, slip_rr,
                steering_angle, normalized_pos, lap_time
            )
            
            f = open(data_file, "wb")
            f.write(packet_data)
            f.flush()
            os.fsync(f.fileno())
            f.close()
            
            ac.log("AC Telemetry: FILE WRITTEN - RPM=" + str(rpm))
        except Exception as e:
            ac.log("AC Telemetry: Write error: " + str(e))

def acShutdown():
    ac.log("AC Telemetry: STOP")
