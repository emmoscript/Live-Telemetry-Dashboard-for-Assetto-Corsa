"""Script para verificar el contenido del archivo de telemetría"""
import struct
from pathlib import Path

DATA_FILE = Path.home() / "Documents" / "Assetto Corsa" / "telemetry_data.bin"

if not DATA_FILE.exists():
    print(f"❌ Archivo no existe: {DATA_FILE}")
else:
    with open(DATA_FILE, "rb") as f:
        data = f.read()
    
    print(f"Tamaño del archivo: {len(data)} bytes")
    print(f"Tamaño esperado: 68 bytes (formato <ii5f4f4fff)")
    print()
    
    # Intentar ambos formatos
    if len(data) >= 68:
        # Formato correcto: 68 bytes
        try:
            values = struct.unpack('<ii5f4f4fff', data[:68])
            print("OK - Datos decodificados con formato <ii5f4f4fff (68 bytes):")
            print(f"  RPM: {values[0]}")
            print(f"  Gear: {values[1]}")
            print(f"  Speed: {values[2]:.1f} km/h")
            print(f"  Throttle: {values[3]:.2f}")
            print(f"  Brake: {values[4]:.2f}")
        except Exception as e1:
            print(f"Error con formato <ii5f4f4fff: {e1}")
            # Intentar formato alternativo: 72 bytes
            if len(data) >= 72:
                try:
                    values = struct.unpack('<iiffffffffffffffff', data[:72])
                    print("OK - Datos decodificados con formato <iiffffffffffffffff (72 bytes):")
                    print(f"  RPM: {values[0]}")
                    print(f"  Gear: {values[1]}")
                    print(f"  Speed: {values[2]:.1f} km/h")
                    print(f"  Throttle: {values[3]:.2f}")
                    print(f"  Brake: {values[4]:.2f}")
                except Exception as e2:
                    print(f"Error con formato <iiffffffffffffffff: {e2}")
                    print(f"Primeros 20 bytes: {data[:20]}")
    else:
        print(f"ERROR - Archivo demasiado pequeño: {len(data)} bytes")
