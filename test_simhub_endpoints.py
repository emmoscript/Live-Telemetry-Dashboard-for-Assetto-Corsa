"""Test para encontrar el endpoint correcto de SimHub"""
import requests

BASE_URL = "http://127.0.0.1:8888"

# Posibles endpoints
endpoints = [
    "/api/data",
    "/api/telemetry",
    "/data",
    "/telemetry",
    "/api",
    "/",
]

print("=" * 60)
print("Buscando endpoint correcto de SimHub")
print("=" * 60)
print(f"Base URL: {BASE_URL}")
print()

for endpoint in endpoints:
    url = BASE_URL + endpoint
    try:
        response = requests.get(url, timeout=1.0)
        print(f"[OK] {endpoint}: {response.status_code}")
        if response.status_code == 200:
            try:
                data = response.json()
                print(f"  -> JSON valido, {len(str(data))} caracteres")
                # Mostrar algunas claves si es un dict
                if isinstance(data, dict):
                    keys = list(data.keys())[:5]
                    print(f"  -> Claves: {keys}")
            except:
                print(f"  -> No es JSON")
    except requests.exceptions.ConnectionError:
        print(f"[ERROR] {endpoint}: No conecta")
    except Exception as e:
        print(f"[ERROR] {endpoint}: {e}")

print()
print("Si ninguno funciona, verifica que:")
print("1. SimHub esté corriendo")
print("2. Web Server esté activo en Settings → General")
print("3. El puerto sea 8888 (o el que configuraste)")
