"""
Script de ayuda para configurar Assetto Corsa para telemetría UDP
Verifica y crea los archivos de configuración necesarios
"""

import os
import platform
from pathlib import Path

def find_assetto_corsa_config_folder():
    """Encuentra la carpeta de configuración de Assetto Corsa"""
    system = platform.system()
    username = os.getenv('USERNAME') or os.getenv('USER')
    
    if system == 'Windows':
        # Carpeta de configuración del usuario
        config_paths = [
            Path(f"C:/Users/{username}/Documents/Assetto Corsa/cfg"),
            Path(f"C:/Users/{username}/Documents/Assetto Corsa/cfg"),
        ]
        
        # Carpeta de instalación (para referencia)
        install_paths = [
            Path("C:/Program Files (x86)/Steam/steamapps/common/assettocorsa"),
            Path("C:/Program Files/Steam/steamapps/common/assettocorsa"),
            Path("C:/Program Files (x86)/Assetto Corsa"),
        ]
    else:
        # Linux/Mac
        config_paths = [
            Path.home() / "Documents" / "Assetto Corsa" / "cfg",
        ]
        install_paths = []
    
    # Buscar carpeta de configuración
    for path in config_paths:
        if path.exists():
            return path, install_paths
    
    # Si no existe, crear la carpeta
    if config_paths:
        config_paths[0].mkdir(parents=True, exist_ok=True)
        return config_paths[0], install_paths
    
    return None, install_paths

def create_udp_config(config_folder):
    """Crea o actualiza el archivo de configuración UDP"""
    config_file = config_folder / "netkar_options.ini"
    
    config_content = """[UDP_TELEMETRY]
ENABLED=1
PORT=9996
IP=127.0.0.1
UPDATE_FREQUENCY=60

# Configuración para tu sistema de telemetría Python
# Este archivo permite que Assetto Corsa envíe datos UDP
# al puerto 9996 en localhost (127.0.0.1)
"""
    
    # Verificar si ya existe
    if config_file.exists():
        print(f"⚠ Archivo ya existe: {config_file}")
        print("   Revisa manualmente que contenga:")
        print("   [UDP_TELEMETRY]")
        print("   ENABLED=1")
        print("   PORT=9996")
        print("   IP=127.0.0.1")
        
        response = input("\n¿Sobrescribir? (s/n): ")
        if response.lower() != 's':
            return False
    
    # Crear/actualizar archivo
    try:
        with open(config_file, 'w') as f:
            f.write(config_content)
        print(f"✓ Archivo creado/actualizado: {config_file}")
        return True
    except PermissionError:
        print(f"✗ Error: Sin permisos para escribir en {config_file}")
        print("   Ejecuta este script como administrador o edita el archivo manualmente")
        return False

def check_firewall():
    """Verifica si el firewall puede estar bloqueando"""
    print("\n" + "="*60)
    print("VERIFICACIÓN DE FIREWALL")
    print("="*60)
    print("El puerto UDP 9996 debe estar abierto.")
    print("\nEn Windows:")
    print("1. Abre 'Windows Defender Firewall con seguridad avanzada'")
    print("2. Crea una regla de entrada para UDP puerto 9996")
    print("3. O temporalmente desactiva el firewall para probar")
    print("\nPresiona Enter para continuar...")
    input()

def main():
    print("="*60)
    print("Configuración de Assetto Corsa para Telemetría UDP")
    print("="*60)
    
    # Encontrar carpeta de configuración
    config_folder, install_paths = find_assetto_corsa_config_folder()
    
    if not config_folder:
        print("✗ No se pudo encontrar la carpeta de configuración")
        print("\nCrea manualmente la carpeta:")
        print("  C:\\Users\\TU_USUARIO\\Documents\\Assetto Corsa\\cfg\\")
        return
    
    print(f"\n✓ Carpeta de configuración encontrada:")
    print(f"  {config_folder}")
    
    # Crear configuración UDP
    print("\n" + "-"*60)
    print("Creando configuración UDP...")
    print("-"*60)
    
    if create_udp_config(config_folder):
        print("\n✓ Configuración UDP creada exitosamente")
    else:
        print("\n⚠ Configuración no completada")
    
    # Mostrar carpeta de instalación si existe
    print("\n" + "-"*60)
    print("Carpetas de instalación encontradas:")
    print("-"*60)
    found_install = False
    for path in install_paths:
        if path.exists():
            print(f"✓ {path}")
            found_install = True
    
    if not found_install:
        print("⚠ No se encontró carpeta de instalación")
        print("   Busca manualmente en:")
        print("   C:\\Program Files (x86)\\Steam\\steamapps\\common\\assettocorsa\\")
    
    # Verificar firewall
    check_firewall()
    
    # Instrucciones finales
    print("\n" + "="*60)
    print("PRÓXIMOS PASOS")
    print("="*60)
    print("1. Abre Assetto Corsa")
    print("2. Ve a Options → General")
    print("3. Verifica que UDP Telemetry esté habilitada")
    print("4. Entra a una sesión de práctica")
    print("5. Ejecuta en otra terminal: python test_udp.py")
    print("6. Si ves paquetes recibidos, ¡funciona!")
    print("\n" + "="*60)

if __name__ == "__main__":
    main()
