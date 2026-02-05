"""Script para verificar los logs de Assetto Corsa"""
import os
from pathlib import Path

LOG_DIR = Path.home() / "Documents" / "Assetto Corsa" / "logs"
PY_LOG = LOG_DIR / "py_log.txt"
MAIN_LOG = LOG_DIR / "log.txt"

def main():
    print("=" * 60)
    print("VERIFICADOR DE LOGS - ASSETTO CORSA")
    print("=" * 60)
    print()
    
    # Verificar si existe el directorio de logs
    if not LOG_DIR.exists():
        print(f"[ERROR] No se encuentra el directorio de logs: {LOG_DIR}")
        print("   Asegurate de haber ejecutado Assetto Corsa al menos una vez")
        return
    
    print(f"[OK] Directorio de logs encontrado: {LOG_DIR}")
    print()
    
    # Verificar py_log.txt
    if PY_LOG.exists():
        print(f"[OK] Archivo py_log.txt encontrado")
        print(f"  Tamaño: {PY_LOG.stat().st_size} bytes")
        print()
        
        # Leer últimas 30 líneas
        try:
            with open(PY_LOG, "r", encoding="utf-8", errors="ignore") as f:
                lines = f.readlines()
                if lines:
                    print("ÚLTIMAS 30 LÍNEAS DE py_log.txt:")
                    print("-" * 60)
                    for line in lines[-30:]:
                        print(line.rstrip())
                    print("-" * 60)
                    print()
                    
                    # Buscar mensajes de AC Telemetry
                    telemetry_lines = [l for l in lines if "AC TELEMETRY" in l.upper() or "AC Telemetry" in l]
                    if telemetry_lines:
                        print(f"[OK] ENCONTRADOS {len(telemetry_lines)} MENSAJES DE AC TELEMETRY:")
                        print("-" * 60)
                        for line in telemetry_lines[-10:]:  # Últimos 10
                            print(line.rstrip())
                        print("-" * 60)
                    else:
                        print("[ADVERTENCIA] NO se encontraron mensajes de 'AC TELEMETRY'")
                        print("   Esto puede significar que:")
                        print("   1. La app no se esta ejecutando")
                        print("   2. La app no esta activada en UI Modules")
                        print("   3. Assetto Corsa no ha cargado la app")
                else:
                    print("[ADVERTENCIA] El archivo py_log.txt esta vacio")
        except Exception as e:
            print(f"❌ Error leyendo py_log.txt: {e}")
    else:
        print(f"[ADVERTENCIA] No se encuentra py_log.txt")
        print("   Esto puede significar que:")
        print("   1. Assetto Corsa no ha ejecutado ninguna app Python")
        print("   2. Los logs no se están generando")
    
    print()
    print("=" * 60)
    print("INSTRUCCIONES PARA VER LOGS EN EL JUEGO")
    print("=" * 60)
    print("""
1. Abre Assetto Corsa
2. Presiona HOME (no F11) para abrir la consola
3. Busca mensajes que empiecen con "AC TELEMETRY:"
4. Si no aparecen, verifica que la app esté activada en:
   Options -> General -> UI Modules -> "AC Telemetry"
    """)
    
    print("=" * 60)
    print("PRÓXIMOS PASOS")
    print("=" * 60)
    print("""
1. Reinicia Assetto Corsa completamente
2. Entra a una sesión (Practice, Race, etc.)
3. Presiona HOME para ver la consola
4. Busca mensajes "AC TELEMETRY VERBOSE: INICIANDO"
5. Si aparecen, el callback debería mostrar "CALLBACK EJECUTANDO"
    """)

if __name__ == "__main__":
    main()
