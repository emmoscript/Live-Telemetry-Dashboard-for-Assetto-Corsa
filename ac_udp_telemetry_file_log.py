import ac
import acsys
import os

udp_socket = None
app_window = None
frame_count = 0
packet_count = 0
log_file = None

def write_log(message):
    """Escribe log tanto a ac.log como a archivo"""
    ac.log(message)
    global log_file
    if log_file is None:
        try:
            log_path = os.path.join(os.path.expanduser("~"), "Documents", "Assetto Corsa", "logs", "ac_udp_telemetry.log")
            log_file = open(log_path, "a")
        except:
            pass
    if log_file:
        try:
            log_file.write(message + "\n")
            log_file.flush()
        except:
            pass

def acMain(ac_version):
    global udp_socket, app_window
    
    write_log("=" * 50)
    write_log("AC UDP Telemetry: STARTING")
    write_log("=" * 50)
    
    # Intentar importar y crear socket
    try:
        import socket
        import struct
        import math
        write_log("AC UDP: Imports OK")
        
        try:
            udp_socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            write_log("AC UDP: Socket created successfully")
        except Exception as e:
            write_log("AC UDP: Socket creation FAILED: " + str(e))
            udp_socket = None
    except Exception as e:
        write_log("AC UDP: Import FAILED: " + str(e))
        udp_socket = None
    
    # Crear ventana y callback
    try:
        app_window = ac.newApp("AC UDP Telemetry")
        ac.setSize(app_window, 200, 50)
        ac.setPosition(app_window, 10, 10)
        ac.addRenderCallback(app_window, onFormRender)
        write_log("AC UDP: App window and callback registered")
    except Exception as e:
        write_log("AC UDP: App window FAILED: " + str(e))
        return "AC UDP Telemetry"
    
    write_log("AC UDP: Initialization complete")
    write_log("=" * 50)
    return "AC UDP Telemetry"

def onFormRender(deltaT):
    global udp_socket, frame_count, packet_count
    
    frame_count = frame_count + 1
    
    # Log cada 600 frames
    if frame_count % 600 == 0:
        write_log("AC UDP: Callback executing - Frame: " + str(frame_count))
    
    if udp_socket is None:
        if frame_count % 600 == 0:
            write_log("AC UDP: WARNING - Socket is None!")
        return
    
    try:
        import struct
        import math
        
        car_id = 0
        
        try:
            rpm = ac.getCarState(car_id, acsys.CS.RPM)
            if rpm is None or rpm < 0:
                if frame_count % 600 == 0:
                    write_log("AC UDP: Not in active session (RPM: " + str(rpm) + ")")
                return
        except Exception as e:
            if frame_count % 600 == 0:
                write_log("AC UDP: Error getting RPM: " + str(e))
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
        
        try:
            packet_format = '<ii5f4f4fff'
            packet_data = struct.pack(
                packet_format,
                rpm, gear, speed_kmh, throttle, brake, clutch,
                engine_temp,
                brake_temp_fl, brake_temp_fr, brake_temp_rl, brake_temp_rr,
                slip_fl, slip_fr, slip_rl, slip_rr,
                steering_angle, normalized_pos, lap_time
            )
            
            udp_socket.sendto(packet_data, ("127.0.0.1", 9996))
            packet_count = packet_count + 1
            
            if packet_count % 300 == 0:
                write_log("AC UDP: Sent " + str(packet_count) + " packets - RPM: " + str(rpm) + ", Speed: " + str(int(speed_kmh)))
        except Exception as e:
            if frame_count % 600 == 0:
                write_log("AC UDP: Send error: " + str(e))
        
    except Exception as e:
        if frame_count % 600 == 0:
            write_log("AC UDP: Render error: " + str(e))

def acShutdown():
    global udp_socket, packet_count, log_file
    write_log("AC UDP: Shutting down - Packets sent: " + str(packet_count))
    if udp_socket:
        try:
            udp_socket.close()
        except:
            pass
    if log_file:
        try:
            log_file.close()
        except:
            pass
