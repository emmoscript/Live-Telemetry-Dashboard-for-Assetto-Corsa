# Configurar UDP Relay de SimHub

## Configuración Completa

### 1. Assetto Corsa (Ya configurado)

El archivo `netkar_options.ini` está configurado para enviar UDP al puerto **20777**.

### 2. SimHub UDP Relay

1. Abre SimHub
2. Ve al menú izquierdo → **"UDP Relay"**
3. Haz clic en **"Add relay"**
4. Configura:
   - **SOURCE UDP PORT**: `20777`
   - **TARGET IP ADDRESS**: `127.0.0.1`
   - **TARGET UDP PORT**: `9996`
5. Haz clic en **"Apply now"**

### 3. Probar

1. Reinicia Assetto Corsa (para que cargue la nueva configuración UDP)
2. Abre SimHub
3. Abre Assetto Corsa y entra a una sesión (Practice, Race, etc.)
4. Ejecuta: `python test_udp.py`
5. Deberías ver paquetes recibidos

## Flujo de Datos

```
Assetto Corsa → UDP puerto 20777
                      ↓
              SimHub UDP Relay (escucha 20777)
                      ↓
              UDP puerto 9996 (127.0.0.1)
                      ↓
              Tu sistema Python
```
