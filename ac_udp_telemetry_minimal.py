import ac
import acsys

def acMain(ac_version):
    ac.log("AC UDP Telemetry: Minimal version loaded")
    app_window = ac.newApp("AC UDP Telemetry")
    ac.setSize(app_window, 200, 50)
    ac.setPosition(app_window, 10, 10)
    ac.log("AC UDP Telemetry: App window created")
    return "AC UDP Telemetry"
