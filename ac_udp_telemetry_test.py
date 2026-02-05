"""
AC UDP Telemetry - Test version without socket first
"""

import ac
import acsys

def acMain(ac_version):
    ac.log("AC UDP Telemetry: TEST VERSION - Starting...")
    ac.log("AC UDP Telemetry: Testing imports...")
    
    try:
        import socket
        ac.log("AC UDP Telemetry: Socket import OK")
    except Exception as e:
        ac.log("AC UDP Telemetry: Socket import FAILED: " + str(e))
        return "AC UDP Telemetry (NO SOCKET)"
    
    try:
        import struct
        ac.log("AC UDP Telemetry: Struct import OK")
    except Exception as e:
        ac.log("AC UDP Telemetry: Struct import FAILED: " + str(e))
        return "AC UDP Telemetry (NO STRUCT)"
    
    try:
        app_window = ac.newApp("AC UDP Telemetry Test")
        ac.setSize(app_window, 200, 50)
        ac.setPosition(app_window, 10, 10)
        ac.log("AC UDP Telemetry: App window created")
    except Exception as e:
        ac.log("AC UDP Telemetry: App window FAILED: " + str(e))
        return "AC UDP Telemetry (ERROR)"
    
    ac.log("AC UDP Telemetry: All imports OK - Module loaded successfully")
    return "AC UDP Telemetry Test"
