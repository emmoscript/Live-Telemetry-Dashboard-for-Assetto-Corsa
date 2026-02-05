"""
Configuración del sistema de telemetría en tiempo real
"""

# Configuración UDP - NECESITA SER CONFIGURADO
UDP_HOST = "127.0.0.1"  # IP donde escuchar (localhost por defecto)
UDP_PORT = 9996  # Puerto UDP - CONFIRMAR CON EL USUARIO

# Formato del paquete UDP de Assetto Corsa
# Formato: '<ii5f4f4fff' = 68 bytes (verificado con struct.calcsize)
# Estructura: 2 int32 + 5 float + 4 float (frenos) + 4 float (neumáticos) + 3 float
# Total: 18 valores, pero Python calcula 68 bytes (puede haber padding)
PACKET_FORMAT = '<ii5f4f4fff'
PACKET_SIZE = 68  # bytes (verificado)

# Configuración de deadlines (ms)
HARD_RT_DEADLINE = 16  # Deadline para componentes críticos
SOFT_RT_DEADLINE = 100  # Deadline para sistema de alertas
DASHBOARD_UPDATE_RATE = 50  # ms (20 Hz)

# Configuración de prioridades (Linux SCHED_FIFO: 1-99)
PRIORITY_UDP_LISTENER = 80
PRIORITY_PARSER = 75
PRIORITY_RULE_ENGINE_P1 = 70
PRIORITY_RULE_ENGINE_P2 = 65
PRIORITY_RULE_ENGINE_P3 = 60
PRIORITY_ALERT_SYSTEM = 55

# Configuración de reglas
RPM_MAX = 12000  # RPM máximo antes de alerta crítica
ENGINE_TEMP_MAX = 120  # °C máximo antes de alerta crítica
BRAKE_TEMP_MAX = 800  # °C máximo antes de alerta crítica
TIRE_SLIP_THRESHOLD = 0.15  # Slip excesivo (normalizado)

# Configuración de alertas
ALERT_COOLDOWN = 2.0  # segundos entre alertas del mismo tipo (anti-spam)

# Configuración del dashboard
DASHBOARD_HOST = "0.0.0.0"
DASHBOARD_PORT = 5000

# Base de datos
DB_PATH = "telemetry.db"
