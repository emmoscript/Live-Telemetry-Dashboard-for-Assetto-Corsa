"""
Configuración del sistema de telemetría en tiempo real.
Mismo método de conexión que el proyecto Java (assetto-corsa): cliente UDP, handshake a host:9996.
"""

# Assetto Corsa: como en Java, nos conectamos al juego en este host:puerto (gameHost:9996)
AC_GAME_HOST = "127.0.0.1"
AC_GAME_PORT = 9996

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
