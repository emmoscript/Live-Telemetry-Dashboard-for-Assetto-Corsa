"""Parser para el formato real de Assetto Corsa UDP (12 bytes)"""
import struct

def parse_ac_packet_12bytes(data):
    """
    Parsea paquete de 12 bytes de Assetto Corsa
    Formato probable: 3 int32 o similar
    """
    if len(data) != 12:
        raise ValueError(f"Paquete debe ser de 12 bytes, recibido {len(data)}")
    
    # Intentar diferentes formatos
    # Formato más probable: 3 int32
    try:
        values = struct.unpack('<iii', data)
        # Interpretación común de AC:
        # values[0] podría ser un identificador o contador
        # values[1] podría ser otro identificador
        # values[2] podría ser un valor de datos
        
        return {
            'format': '3 int32',
            'values': values,
            'raw': data.hex()
        }
    except:
        pass
    
    # Formato alternativo: 2 int32 + 1 float
    try:
        values = struct.unpack('<iif', data)
        return {
            'format': '2 int32 + 1 float',
            'values': values,
            'raw': data.hex()
        }
    except:
        pass
    
    return None

# Test
if __name__ == "__main__":
    test_data = bytes.fromhex('010000000100000000000000')
    result = parse_ac_packet_12bytes(test_data)
    print("Resultado:", result)
