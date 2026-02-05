import ac
import acsys

udp_socket = None
app_window = None
frame_count = 0
packet_count = 0

def acMain(ac_version):
    global udp_socket, app_window
    
    ac.log("AC UDP Telemetry: Starting...")
    
    # Intentar importar socket
    try:
        import socket
        import struct
        import math
        
        try:
            udp_socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            ac.log("AC UDP Telemetry: Socket created")
        except Exception as e:
            ac.log("AC UDP Telemetry: Socket error: " + str(e))
            udp_socket = None
    except Exception as e:
        ac.log("AC UDP Telemetry: Import error: " + str(e))
        udp_socket = None
    
    try:
        app_window = ac.newApp("AC UDP Telemetry")
        ac.setSize(app_window, 200, 50)
        ac.setPosition(app_window, 10, 10)
        ac.addRenderCallback(app_window, onFormRender)
        ac.log("AC UDP Telemetry: App initialized")
    except Exception as e:
        ac.log("AC UDP Telemetry: App init error: " + str(e))
        return "AC UDP Telemetry"
    
    return "AC UDP Telemetry"

def onFormRender(deltaT):
    global udp_socket, frame_count, packet_count
    
    frame_count = frame_count + 1
    
    if udp_socket is None:
        return
    
    try:
        import struct
        import math
        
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
            ac.log("AC UDP: Sent " + str(packet_count) + " packets")
        
    except:
        pass

def acShutdown():
    global udp_socket
    if udp_socket:
        try:
            udp_socket.close()
        except:
            pass
