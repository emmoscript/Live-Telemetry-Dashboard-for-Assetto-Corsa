"""Script para configurar Assetto Corsa para enviar UDP a SimHub Relay"""
import os
from pathlib import Path

def configure_assetto_corsa_udp():
    """Configura AC para enviar UDP al puerto que SimHub Relay escucha"""
    
    config_path = Path.home() / "Documents" / "Assetto Corsa" / "cfg" / "netkar_options.ini"
    
    print("=" * 60)
    print("Configuracion de Assetto Corsa para UDP Relay")
    print("=" * 60)
    print()
    print(f"Archivo: {config_path}")
    print()
    
    if not config_path.exists():
        print("[ERROR] Archivo no existe. Creandolo...")
        config_path.parent.mkdir(parents=True, exist_ok=True)
    
    # Leer contenido actual
    current_content = ""
    if config_path.exists():
        with open(config_path, 'r', encoding='utf-8', errors='ignore') as f:
            current_content = f.read()
    
    # Configuracion UDP para SimHub Relay
    udp_config = """[UDP_TELEMETRY]
ENABLED=1
PORT=20777
IP=127.0.0.1
UPDATE_FREQUENCY=60

# Configuracion para SimHub UDP Relay
# SimHub Relay escuchara en el puerto 20777 y reenviara a 127.0.0.1:9996
"""
    
    # Verificar si ya existe la configuracion
    if "[UDP_TELEMETRY]" in current_content:
        print("[INFO] Configuracion UDP ya existe en el archivo")
        print("Verifica que tenga:")
        print("  PORT=20777")
        print("  IP=127.0.0.1")
        print()
        response = input("¿Sobrescribir? (s/n): ")
        if response.lower() != 's':
            print("Cancelado.")
            return
    
    # Escribir configuracion
    try:
        # Si no existe la seccion, agregarla
        if "[UDP_TELEMETRY]" not in current_content:
            with open(config_path, 'a', encoding='utf-8') as f:
                f.write("\n" + udp_config)
        else:
            # Reemplazar seccion existente
            lines = current_content.split('\n')
            new_lines = []
            in_udp_section = False
            
            for line in lines:
                if line.strip().startswith('[UDP_TELEMETRY]'):
                    in_udp_section = True
                    new_lines.append('[UDP_TELEMETRY]')
                    new_lines.append('ENABLED=1')
                    new_lines.append('PORT=20777')
                    new_lines.append('IP=127.0.0.1')
                    new_lines.append('UPDATE_FREQUENCY=60')
                    new_lines.append('')
                elif in_udp_section and line.strip().startswith('['):
                    in_udp_section = False
                    new_lines.append(line)
                elif not in_udp_section:
                    new_lines.append(line)
            
            with open(config_path, 'w', encoding='utf-8') as f:
                f.write('\n'.join(new_lines))
        
        print("[OK] Configuracion actualizada")
        print()
        print("PRÓXIMOS PASOS:")
        print("1. Reinicia Assetto Corsa")
        print("2. Configura SimHub UDP Relay:")
        print("   - SOURCE UDP PORT: 20777")
        print("   - TARGET IP: 127.0.0.1")
        print("   - TARGET UDP PORT: 9996")
        print("3. Ejecuta: python test_udp.py")
        
    except Exception as e:
        print(f"[ERROR] No se pudo escribir: {e}")

if __name__ == "__main__":
    configure_assetto_corsa_udp()
