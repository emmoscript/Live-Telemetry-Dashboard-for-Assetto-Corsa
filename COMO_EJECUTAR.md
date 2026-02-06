# Cómo ejecutar el dashboard de telemetría

## 1. Requisitos

- **Python 3.8+**
- **Assetto Corsa** instalado en el mismo PC (o en la red, cambiando `AC_GAME_HOST` en `config.py`)

## 2. Configurar Assetto Corsa para UDP

Por defecto el dashboard **escucha** en el puerto **9996**; Assetto Corsa debe **enviar** la telemetría a este programa.

1. **Dentro del juego**: Ve a **Opciones** (o **Settings**) → **Apps** / **UDP** / **Telemetría** (nombre puede variar).
2. **Activa** la salida UDP.
3. **IP de destino**: la IP del PC donde corre `python main.py`:
   - Si juego y dashboard están en el **mismo PC**: usa **127.0.0.1**
   - Si el dashboard está en **otro PC** de la red: usa la IP de ese PC (ej. 10.0.0.93; la verás al arrancar el servidor).
4. **Puerto**: **9996** (debe coincidir con `AC_GAME_PORT` en `config.py`).

En algunas versiones la configuración está en:
- `Documents\Assetto Corsa\cfg\` en archivos como `udp_config.ini` o en la app "UDP" del menú de contenido.

5. **Abre una sesión** (vuelta libre o carrera) para que empiece a enviar datos.

## 3. Instalar dependencias de Python

En una terminal, entra a la carpeta del proyecto y crea un entorno virtual (recomendado):

```bash
cd "d:\CodeProjects\Live Telemetry\PETR- LTD - UNIBE"
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

Si no usas venv:

```bash
cd "d:\CodeProjects\Live Telemetry\PETR- LTD - UNIBE"
pip install -r requirements.txt
```

## 4. Ejecutar el sistema

Desde la misma carpeta (con el venv activado si lo usas):

```bash
python main.py
```

Deberías ver algo como:

```
Sistema de telemetría en tiempo real - Assetto Corsa
Conexión: 127.0.0.1:9996
Dashboard: http://0.0.0.0:5000
Conectando a Assetto Corsa en 127.0.0.1:9996...
```

- Si **Assetto Corsa no está abierto** o no tiene UDP activo: verás "Esperando Assetto Corsa..." cada segundo hasta que conecte.
- Cuando conecte: "Assetto Corsa connected: car=... driver=... track=..." y empezarán a salir líneas de paquetes recibidos.

## 5. Abrir el dashboard en el navegador

Abre el navegador y ve a:

**http://localhost:5000**

Ahí verás el dashboard (marcha, velocidad, RPM, throttle, freno, etc.). Los datos se actualizan en tiempo real mientras conduces en Assetto Corsa.

## 6. Detener

En la terminal donde corre `python main.py`, pulsa **Ctrl+C**. Se generará un reporte de la sesión y se guardará en un archivo JSON.

---

## Resumen rápido

| Paso | Acción |
|------|--------|
| 1 | Configurar UDP en Assetto Corsa (puerto 9996) |
| 2 | `pip install -r requirements.txt` |
| 3 | Abrir Assetto Corsa y entrar a pista |
| 4 | `python main.py` |
| 5 | Abrir **http://localhost:5000** en el navegador |
