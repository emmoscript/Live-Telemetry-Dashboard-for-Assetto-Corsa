# Investigación: Soluciones para Telemetría de Assetto Corsa

## Problema Actual
- AC Python apps no tienen acceso al módulo `socket`
- UDP nativo de AC solo envía paquetes keepalive de 12 bytes
- Necesitamos telemetría completa en tiempo real

## Soluciones Encontradas

### 1. Shared Memory (Más Común)
**Librerías:**
- `acTelemetry` (C#) - Lee shared memory directamente
- `acWrapper` (Python) - Wrapper para shared memory
- `pyac` - Python bindings para AC shared memory

**Ventajas:**
- Acceso directo a datos completos
- No requiere UDP
- Funciona fuera del proceso de AC

**Desventajas:**
- Requiere librerías específicas
- Puede necesitar permisos especiales

### 2. SimHub Integration
**Cómo funciona:**
- SimHub lee shared memory de AC
- SimHub expone datos vía WebSocket/HTTP
- Nuestro sistema lee de SimHub

**Ventajas:**
- SimHub ya está instalado
- Datos completos disponibles

**Desventajas:**
- Dependencia externa
- Latencia adicional

### 3. ACC (Assetto Corsa Competizione)
**Nota:** ACC tiene API nativa mejor documentada
- REST API para telemetría
- WebSocket para tiempo real
- Más fácil de integrar

### 4. Python Apps con File I/O
**Alternativa que intentamos:**
- AC Python app escribe a archivo
- Proceso externo lee archivo y envía UDP
- Funciona pero tiene latencia

## Recomendación

**Opción 1: Usar Shared Memory directamente**
```python
# Investigar: pyac o acWrapper
# Leer shared memory de AC directamente
```

**Opción 2: Integrar con SimHub**
```python
# SimHub ya está instalado
# Leer datos de SimHub vía WebSocket/HTTP
# Ya intentamos esto pero no encontramos endpoints públicos
```

**Opción 3: Aceptar limitaciones**
- Usar datos simulados para desarrollo
- Implementar datos reales cuando tengamos más tiempo
- El sistema funciona completamente con simulados

## Próximos Pasos

1. Investigar `pyac` o `acWrapper` para Python
2. Verificar si SimHub expone API documentada
3. Considerar usar ACC en lugar de AC original
4. Mantener simulador para desarrollo mientras tanto
