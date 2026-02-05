# Instrucciones: Conectar con Datos Reales de Assetto Corsa

## Método: Shared Memory

Este es el método más confiable para obtener datos reales de AC.

## Pasos

### 1. Detener el Simulador

Si tienes `telemetry_simulator.py` corriendo, detenlo (Ctrl+C).

### 2. Iniciar el Sistema Principal

En una terminal:
```bash
python main.py
```

Esto iniciará el dashboard en `http://127.0.0.1:5000`

### 3. Iniciar el Lector de Shared Memory

En **otra terminal**:
```bash
python ac_telemetry_real.py
```

Este script:
- Lee shared memory de AC directamente
- Convierte los datos al formato del sistema
- Los envía por UDP al puerto 9996

### 4. Abrir Assetto Corsa

1. Abre Assetto Corsa
2. Entra a una sesión:
   - Practice
   - Race
   - Qualifying
   - Hotlap

**IMPORTANTE:** El shared memory solo existe cuando estás en una sesión activa (no en el menú).

### 5. Verificar Conexión

En la terminal de `ac_telemetry_real.py` deberías ver:
```
[OK] Conectado a Assetto Corsa!
     Leyendo datos en tiempo real...
[00001] Datos enviados - Tasa: 60.0 Hz
```

En el dashboard deberías ver:
- RPM cambiando según el motor
- Velocidad según tu conducción
- Throttle/Brake según tus inputs
- Temperaturas reales

## Solución de Problemas

### "Esperando que AC cree shared memory..."

**Causa:** AC no está corriendo o no estás en una sesión activa.

**Solución:**
1. Asegúrate de que AC esté corriendo
2. Entra a Practice/Race/Qualifying (no solo al menú)
3. Espera unos segundos

### "Error parseando datos"

**Causa:** La estructura del shared memory puede variar según la versión de AC.

**Solución:** 
- Verifica que estés usando una versión reciente de AC
- El script está diseñado para funcionar con la mayoría de versiones

### No aparecen datos en el dashboard

**Causa:** El puerto 9996 puede estar en uso o hay un problema de conexión.

**Solución:**
1. Verifica que `main.py` esté corriendo
2. Verifica que `ac_telemetry_real.py` esté enviando datos
3. Revisa los logs en ambas terminales

## Alternativa: Usar Simulador

Si no puedes usar shared memory, puedes seguir usando el simulador:
```bash
python telemetry_simulator.py
```

Esto generará datos simulados pero realistas para probar el sistema.
