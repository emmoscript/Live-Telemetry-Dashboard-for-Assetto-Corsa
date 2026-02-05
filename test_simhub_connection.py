"""Test rápido para verificar conexión con SimHub Web Server"""
import requests
import json

SIMHUB_URL = "http://127.0.0.1:8888/api/data"

print("=" * 60)
print("Test de Conexión con SimHub Web Server")
print("=" * 60)
print(f"URL: {SIMHUB_URL}")
print()

try:
    print("Intentando conectar...")
    response = requests.get(SIMHUB_URL, timeout=2.0)
    
    if response.status_code == 200:
        print("✓ Conexión exitosa!")
        print()
        
        data = response.json()
        print("Datos recibidos:")
        print("-" * 60)
        
        # Mostrar algunos campos clave
        print(f"RPM: {data.get('Rpm', 'N/A')}")
        print(f"Speed: {data.get('SpeedKmh', 'N/A')} km/h")
        print(f"Gear: {data.get('Gear', 'N/A')}")
        print(f"Throttle: {data.get('Throttle', 'N/A')}")
        print(f"Brake: {data.get('Brake', 'N/A')}")
        print()
        print("✓ SimHub está funcionando y enviando datos")
        print()
        print("Ahora ejecuta: python simhub_web_reader.py")
    else:
        print(f"✗ Error HTTP {response.status_code}")
        print(f"Respuesta: {response.text[:200]}")
        
except requests.exceptions.ConnectionError:
    print("✗ No se puede conectar a SimHub")
    print()
    print("Verifica que:")
    print("1. SimHub esté corriendo")
    print("2. El Web Server esté activo (puerto 8888)")
    print("3. Assetto Corsa esté corriendo y en una sesión activa")
    print("4. SimHub haya detectado AC")
except Exception as e:
    print(f"✗ Error: {e}")
