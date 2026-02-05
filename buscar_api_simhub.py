"""Buscar la API de datos de SimHub en el HTML"""
import requests
import re
import json

BASE_URL = "http://127.0.0.1:8888"
found_url = None

print("=" * 60)
print("Buscando API de datos en SimHub")
print("=" * 60)

# Obtener HTML principal
try:
    response = requests.get(BASE_URL + "/", timeout=2.0)
    html = response.text
    
    # Buscar referencias a API, JSON, data, telemetry
    print("Buscando referencias a API en el HTML...")
    
    # Buscar URLs en el HTML
    urls = re.findall(r'["\']([^"\']*api[^"\']*)["\']', html, re.IGNORECASE)
    urls += re.findall(r'["\']([^"\']*data[^"\']*)["\']', html, re.IGNORECASE)
    urls += re.findall(r'["\']([^"\']*telemetry[^"\']*)["\']', html, re.IGNORECASE)
    urls += re.findall(r'["\']([^"\']*json[^"\']*)["\']', html, re.IGNORECASE)
    
    # Probar URLs encontradas
    unique_urls = list(set(urls))
    print(f"\nEncontradas {len(unique_urls)} URLs potenciales")
    
    for url in unique_urls[:20]:  # Limitar a 20
        if url.startswith('/') or url.startswith('http'):
            if not url.startswith('http'):
                url = BASE_URL + url
            
            try:
                resp = requests.get(url, timeout=1.0)
                if resp.status_code == 200:
                    try:
                        data = resp.json()
                        print(f"\n[OK] {url}")
                        print(f"   JSON valido!")
                        if isinstance(data, dict):
                            keys = list(data.keys())[:10]
                            print(f"   Claves: {keys}")
                            # Verificar si tiene datos de telemetria
                            if any(k.lower() in ['rpm', 'speed', 'gear', 'throttle'] for k in keys):
                                print(f"   -> CONTIENE DATOS DE TELEMETRIA!")
                                found_url = url
                                break
                    except:
                        if 'json' in url.lower() or 'data' in url.lower():
                            print(f"[INFO] {url}: Status 200 pero no es JSON")
            except:
                pass
    
    # Probar endpoints comunes de SimHub
    print("\n\nProbando endpoints comunes de SimHub:")
    endpoints = [
        "/api/telemetry",
        "/api/data",
        "/api/current",
        "/telemetry",
        "/data",
        "/current",
        "/api",
        "/ws",  # WebSocket
        "/socket.io",  # Socket.IO
    ]
    
    for endpoint in endpoints:
        try:
            resp = requests.get(BASE_URL + endpoint, timeout=1.0)
            if resp.status_code == 200:
                try:
                    data = resp.json()
                    print(f"[OK] {endpoint}: JSON valido")
                    if isinstance(data, dict):
                        keys = list(data.keys())[:10]
                        print(f"   Claves: {keys}")
                        if any(k.lower() in ['rpm', 'speed', 'gear'] for k in keys):
                            print(f"   -> CONTIENE DATOS DE TELEMETRIA!")
                            found_url = BASE_URL + endpoint
                            break
                except:
                    pass
        except:
            pass
    
    print("\n[ADVERTENCIA] No se encontro endpoint de datos JSON")
    print("SimHub puede usar WebSockets en lugar de HTTP REST")
    print("O los datos pueden estar en una ruta diferente")
    
except Exception as e:
    print(f"[ERROR] {e}")
