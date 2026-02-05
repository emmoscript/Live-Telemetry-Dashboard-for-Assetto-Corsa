# Solución: Formato de 12 Bytes

## Problema

Assetto Corsa está enviando paquetes de **12 bytes** en lugar de 68 bytes.

El formato recibido: `010000000100000000000000`
- Se decodifica como: `3 int32 = (1, 1, 0)`

## Posibles Causas

1. **AC está enviando un formato básico/control** - No el formato completo de telemetría
2. **Configuración incompleta** - AC necesita configuración adicional
3. **Formato diferente** - AC usa un formato diferente al esperado

## Soluciones

### Opción 1: Verificar Configuración de AC

El archivo `netkar_options.ini` puede necesitar más opciones:

```ini
[UDP_TELEMETRY]
ENABLED=1
PORT=20777
IP=127.0.0.1
UPDATE_FREQUENCY=60
PHYSICS_UPDATE_RATE=60
```

### Opción 2: Adaptar Parser

Si este es el formato real, necesitamos:
1. Ver más paquetes mientras conduces (para ver si cambian los valores)
2. Adaptar el parser para este formato
3. O usar valores por defecto/estimados

### Opción 3: Verificar si AC Envía Múltiples Paquetes

AC puede enviar múltiples tipos de paquetes:
- Paquetes de control (12 bytes)
- Paquetes de física (más bytes)

## Próximo Paso

**Conduce en AC** y observa si los valores en los paquetes cambian. Si siempre son `(1, 1, 0)`, es un keepalive. Si cambian, podemos mapearlos a telemetría.
