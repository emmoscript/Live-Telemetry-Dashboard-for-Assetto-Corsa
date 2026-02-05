"""Adaptar parser para formato de 12 bytes de AC"""
import struct
from config import PACKET_FORMAT

def parse_12byte_packet(data):
    """
    Parsea paquete de 12 bytes de AC
    Formato: 3 int32 (probablemente contador, identificador, valor)
    """
    if len(data) != 12:
        return None
    
    try:
        # Formato: 3 int32
        values = struct.unpack('<iii', data)
        
        # Los valores (1, 1, 0) sugieren que puede ser:
        # - Un paquete de control/keepalive
        # - O un formato muy básico
        
        # Por ahora, crear un paquete con valores por defecto
        # basado en estos valores si tienen sentido
        counter = values[0]
        identifier = values[1]
        value = values[2]
        
        # Si value es 0, probablemente es un keepalive
        # Necesitamos ver más paquetes para entender el formato
        
        return {
            'counter': counter,
            'identifier': identifier,
            'value': value,
            'raw': data.hex()
        }
    except:
        return None

# Test
if __name__ == "__main__":
    test_data = bytes.fromhex('010000000100000000000000')
    result = parse_12byte_packet(test_data)
    print("Resultado:", result)
    print()
    print("NOTA: Este formato de 12 bytes parece ser muy basico.")
    print("Puede ser que AC necesite configuracion adicional para enviar")
    print("el formato completo de telemetria, o este es un formato diferente.")
