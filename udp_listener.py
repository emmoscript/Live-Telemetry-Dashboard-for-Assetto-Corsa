"""
UDP Listener - Componente Hard Real-Time
Recibe paquetes UDP de Assetto Corsa con prioridad máxima
"""

import socket
import threading
import time
import os
import sys
from collections import deque
from config import UDP_HOST, UDP_PORT, PACKET_SIZE, PRIORITY_UDP_LISTENER

class UDPListener:
    """Receptor UDP con prioridad RT y ring buffer lock-free"""
    
    def __init__(self, parser):
        self.parser = parser
        self.socket = None
        self.running = False
        self.ring_buffer = deque(maxlen=100)  # Buffer circular lock-free
        self.packet_count = 0
        self.lost_packets = 0
        
    def configure_rt_priority(self):
        """Configura prioridad de tiempo real para este thread"""
        try:
            if sys.platform == 'linux':
                # SCHED_FIFO = 1 en Linux
                SCHED_FIFO = 1
                param = os.sched_param(PRIORITY_UDP_LISTENER)
                os.sched_setscheduler(0, SCHED_FIFO, param)
                print(f"✓ UDP Listener configurado con prioridad RT: {PRIORITY_UDP_LISTENER}")
            elif sys.platform == 'win32':
                import ctypes
                kernel32 = ctypes.windll.kernel32
                handle = kernel32.GetCurrentProcess()
                kernel32.SetPriorityClass(handle, 0x00000080)  # HIGH_PRIORITY_CLASS
                thread_handle = kernel32.GetCurrentThread()
                kernel32.SetThreadPriority(thread_handle, 2)  # THREAD_PRIORITY_HIGHEST
                print("✓ UDP Listener configurado con prioridad alta (Windows)")
        except PermissionError:
            print("⚠ Advertencia: Sin permisos para RT scheduling. Ejecutar con sudo (Linux) o como administrador (Windows)")
        except Exception as e:
            print(f"⚠ Error configurando prioridad: {e}")
    
    def start(self):
        """Inicia el listener UDP"""
        self.configure_rt_priority()
        
        try:
            self.socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            self.socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            # Buffer grande para evitar pérdidas
            self.socket.setsockopt(socket.SOL_SOCKET, socket.SO_RCVBUF, 65536)
            self.socket.bind((UDP_HOST, UDP_PORT))
            self.socket.settimeout(0.1)  # Timeout corto para no bloquear indefinidamente
            
            print(f"✓ UDP Listener iniciado en {UDP_HOST}:{UDP_PORT}")
            self.running = True
            
            while self.running:
                try:
                    data, addr = self.socket.recvfrom(65536)  # Recibir hasta 64KB
                    
                    # Aceptar paquetes de 72 bytes (formato completo) o 12 bytes (keepalive)
                    if len(data) == PACKET_SIZE or len(data) == 12:
                        # Agregar timestamp de recepción
                        timestamp = time.time()
                        self.ring_buffer.append((data, timestamp))
                        self.packet_count += 1
                        if self.packet_count <= 10 or self.packet_count % 100 == 0:
                            print(f"[UDP] Paquete #{self.packet_count} recibido: {len(data)} bytes")
                    else:
                        self.lost_packets += 1
                        if self.lost_packets % 100 == 0:  # Log cada 100 paquetes perdidos
                            print(f"⚠ Paquete de tamaño inesperado: {len(data)} bytes (esperado {PACKET_SIZE} o 12)")
                        
                except socket.timeout:
                    # Timeout normal, continuar
                    continue
                except Exception as e:
                    if self.running:
                        print(f"⚠ Error recibiendo paquete UDP: {e}")
                    break
                    
        except OSError as e:
            print(f"✗ Error iniciando UDP Listener: {e}")
            print(f"  Verifica que el puerto {UDP_PORT} no esté en uso")
            print(f"  En Linux, puede requerir permisos: sudo setcap 'cap_net_bind_service=+ep' $(which python3)")
        finally:
            self.stop()
    
    def get_next_packet(self):
        """Obtiene el siguiente paquete del buffer (llamado por Parser)"""
        if self.ring_buffer:
            return self.ring_buffer.popleft()
        return None
    
    def stop(self):
        """Detiene el listener"""
        self.running = False
        if self.socket:
            self.socket.close()
        print(f"UDP Listener detenido. Paquetes recibidos: {self.packet_count}, Perdidos: {self.lost_packets}")
