"""
Script para ver los logs de Assetto Corsa
Muestra los archivos de log más recientes
"""

import os
from pathlib import Path
from datetime import datetime

def find_ac_logs():
    """Encuentra los archivos de log de Assetto Corsa"""
    username = os.getenv('USERNAME') or os.getenv('USER')
    
    # Ubicaciones comunes de logs
    log_paths = [
        Path(f"C:/Users/{username}/Documents/Assetto Corsa/logs"),
        Path(f"C:/Users/{username}/AppData/Local/AC/logs"),
        Path(f"C:/Users/{username}/Documents/Assetto Corsa"),
    ]
    
    logs_found = []
    
    for log_path in log_paths:
        if log_path.exists():
            # Buscar archivos .log o .txt
            for file in log_path.rglob("*.log"):
                logs_found.append(file)
            for file in log_path.rglob("*.txt"):
                if "log" in file.name.lower() or "error" in file.name.lower():
                    logs_found.append(file)
    
    return logs_found

def show_recent_logs():
    """Muestra los logs más recientes"""
    print("=" * 60)
    print("Buscando logs de Assetto Corsa...")
    print("=" * 60)
    
    logs = find_ac_logs()
    
    if not logs:
        print("\n[ADVERTENCIA] No se encontraron archivos de log automáticamente.")
        print("\nUbicaciones comunes de logs:")
        print("  1. C:\\Users\\TU_USUARIO\\Documents\\Assetto Corsa\\logs\\")
        print("  2. C:\\Users\\TU_USUARIO\\AppData\\Local\\AC\\logs\\")
        print("\nO usa la consola en el juego (F11)")
        return
    
    # Ordenar por fecha de modificación (más recientes primero)
    logs.sort(key=lambda x: x.stat().st_mtime, reverse=True)
    
    print(f"\n[OK] Se encontraron {len(logs)} archivos de log")
    print("\nArchivos más recientes:")
    print("-" * 60)
    
    for i, log_file in enumerate(logs[:5], 1):  # Mostrar solo los 5 más recientes
        mod_time = datetime.fromtimestamp(log_file.stat().st_mtime)
        size = log_file.stat().st_size
        print(f"{i}. {log_file.name}")
        print(f"   Ubicación: {log_file}")
        print(f"   Modificado: {mod_time.strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"   Tamaño: {size:,} bytes")
        print()
    
    # Mostrar contenido del más reciente
    if logs:
        print("=" * 60)
        print(f"Últimas 30 líneas de: {logs[0].name}")
        print("=" * 60)
        
        try:
            with open(logs[0], 'r', encoding='utf-8', errors='ignore') as f:
                lines = f.readlines()
                # Mostrar últimas 30 líneas
                for line in lines[-30:]:
                    # Buscar líneas relacionadas con UDP Telemetry
                    if 'UDP' in line.upper() or 'TELEMETRY' in line.upper() or 'AC UDP' in line.upper():
                        print(f"[TELEMETRY] {line.rstrip()}")
                    elif 'ERROR' in line.upper() or 'EXCEPTION' in line.upper():
                        print(f"[ERROR] {line.rstrip()}")
        except Exception as e:
            print(f"Error leyendo el archivo: {e}")

def show_console_instructions():
    """Muestra instrucciones para ver logs en el juego"""
    print("\n" + "=" * 60)
    print("CÓMO VER LOGS EN ASSETTO CORSA (EN EL JUEGO)")
    print("=" * 60)
    print("""
1. Abre Assetto Corsa
2. Presiona F11 (esto abre la consola de desarrollo)
3. O ve a: Options → General → Developer Mode (actívalo)
4. Los mensajes de las apps aparecerán en la consola

También puedes:
- Presionar F12 para captura de pantalla con información de debug
- Los logs se guardan automáticamente en archivos .log

BUSCAR MENSAJES DE LA APP:
- Busca líneas que digan "AC UDP Telemetry"
- Busca errores que empiecen con "ERROR" o "Exception"
- Los mensajes aparecen en tiempo real mientras juegas
    """)

if __name__ == "__main__":
    show_recent_logs()
    show_console_instructions()
    
    print("\n" + "=" * 60)
    print("PRÓXIMOS PASOS")
    print("=" * 60)
    print("""
1. Abre Assetto Corsa
2. Presiona F11 para ver la consola
3. Entra a una sesión de práctica
4. Busca mensajes que digan "AC UDP Telemetry"
5. Si ves errores, cópialos y compártelos
    """)
