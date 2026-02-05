# Solución Alternativa: Socket No Disponible

## 🔴 Problema Identificado

El log muestra:
```
AC UDP: Import FAILED: No module named '_socket'
```

**Assetto Corsa NO tiene el módulo `socket` disponible** en su versión de Python.

## ✅ Solución Implementada

He creado una **solución alternativa** que usa archivos:

1. **App de Python en AC**: Escribe datos a un archivo binario
2. **Bridge Python externo**: Lee el archivo y envía por UDP

### Archivos Creados:

1. **`ac_telemetry_file_writer.py`** - App en AC que escribe datos a archivo
2. **`file_to_udp_bridge.py`** - Script Python que lee el archivo y envía UDP

## 🚀 Cómo Usar

### Paso 1: La app en AC ya está instalada
- Escribe datos a: `C:\Users\emilm\Documents\Assetto Corsa\telemetry_data.bin`

### Paso 2: Ejecutar el Bridge

En una terminal, ejecuta:
```bash
python file_to_udp_bridge.py
```

Este script:
- Lee el archivo `telemetry_data.bin`
- Detecta cuando se actualiza
- Envía los datos por UDP al puerto 9996

### Paso 3: Ejecutar el Receptor

En otra terminal, ejecuta:
```bash
python test_udp.py
```

O el sistema completo:
```bash
python main.py
```

## 📊 Flujo de Datos

```
Assetto Corsa (app Python)
    ↓ (escribe archivo)
telemetry_data.bin
    ↓ (lee archivo)
file_to_udp_bridge.py
    ↓ (envía UDP)
127.0.0.1:9996
    ↓ (recibe)
tu_sistema_python (test_udp.py o main.py)
```

## ⚡ Ventajas

- ✅ Funciona sin módulo socket en AC
- ✅ Mismo formato de datos
- ✅ Misma latencia (archivo se actualiza a 60 Hz)
- ✅ Fácil de depurar

## 🎯 Próximos Pasos

1. **Reinicia Assetto Corsa** (para cargar la nueva app)
2. **Entra a Practice y conduce**
3. **Ejecuta el bridge**:
   ```bash
   python file_to_udp_bridge.py
   ```
4. **Ejecuta el receptor** (en otra terminal):
   ```bash
   python test_udp.py
   ```

Deberías ver paquetes siendo recibidos.
