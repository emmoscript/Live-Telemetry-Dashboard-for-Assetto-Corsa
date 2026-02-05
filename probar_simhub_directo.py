"""Probar directamente qué responde SimHub"""
import requests
import json

BASE_URL = "http://127.0.0.1:8888"

print("=" * 60)
print("Probando SimHub Web Server directamente")
print("=" * 60)
print(f"Base URL: {BASE_URL}")
print()

# Probar root
print("1. Probando / (root):")
try:
    response = requests.get(BASE_URL + "/", timeout=2.0)
    print(f"   Status: {response.status_code}")
    print(f"   Content-Type: {response.headers.get('Content-Type', 'N/A')}")
    print(f"   Tamaño: {len(response.text)} caracteres")
    if len(response.text) < 500:
        print(f"   Contenido: {response.text[:200]}")
    else:
        print(f"   Primeros 200 chars: {response.text[:200]}")
except Exception as e:
    print(f"   Error: {e}")

print()

# Probar endpoints comunes
endpoints = [
    "/api/telemetry",
    "/api/data",
    "/telemetry",
    "/data",
    "/api",
    "/json",
    "/api/json",
]

print("2. Probando endpoints comunes:")
for endpoint in endpoints:
    try:
        response = requests.get(BASE_URL + endpoint, timeout=1.0)
        if response.status_code == 200:
            try:
                data = response.json()
                print(f"   [OK] {endpoint}: JSON valido")
                if isinstance(data, dict):
                    print(f"      Claves: {list(data.keys())[:10]}")
                    # Buscar datos de telemetria
                    if "Rpm" in data or "rpm" in data or "SpeedKmh" in data:
                        print(f"      -> Contiene datos de telemetria!")
            except:
                print(f"   [OK] {endpoint}: Status 200 pero no es JSON")
        elif response.status_code != 404:
            print(f"   [{response.status_code}] {endpoint}")
    except Exception as e:
        pass

print()
print("3. Si ninguno funciona, SimHub puede usar:")
print("   - WebSockets en lugar de HTTP REST")
print("   - Un formato diferente de API")
print("   - Requerir autenticacion")
print()
print("SOLUCION ALTERNATIVA: Buscar en SimHub Settings -> Plugins")
print("   si hay 'UDP Output' o 'Network Output' que envie datos por UDP")
