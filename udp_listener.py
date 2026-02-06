"""
Listener de telemetría - Traducción del Java ACConnector.
Mismo flujo: DatagramSocket (cliente) → handshake a gameHost:9996 → receive response
→ send SUBSCRIBE_UPDATE → receive data update loop.
"""

import time
import os
import sys
from collections import deque
from config import AC_GAME_HOST, AC_GAME_PORT, PRIORITY_UDP_LISTENER
from ac_connector import ACConnector

class ACListener:
    """Conecta a Assetto Corsa igual que el Java: handshake + subscribe + receive loop."""
    
    def __init__(self, parser):
        self.parser = parser
        self.ac_connector = None
        self.running = False
        self.ring_buffer = deque(maxlen=5)
        self.packet_count = 0
        self.lost_packets = 0
        self._last_fail_msg = 0
        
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
    
    def _push_packet(self, data: bytes, timestamp: float):
        """Añade paquete al ring buffer (callback del AC connector)."""
        self.ring_buffer.append((data, timestamp))
        self.packet_count += 1
        if self.packet_count <= 10 or self.packet_count % 100 == 0:
            print(f"[AC] Paquete #{self.packet_count} recibido: {len(data)} bytes")

    def start(self):
        """Mismo flujo que Java: handshake → subscribe_update → receive loop. Reintenta si falla."""
        self.configure_rt_priority()
        print("Conectando a Assetto Corsa (mismo método que el proyecto Java) en %s:%s..." % (AC_GAME_HOST, AC_GAME_PORT))
        self.running = True
        retry_delay = 1
        try:
            while self.running:
                conn = ACConnector(AC_GAME_HOST, AC_GAME_PORT)
                self.ac_connector = conn
                if not conn.connect():
                    if time.time() - self._last_fail_msg > 4:
                        print("  No hay respuesta (handshake timeout). ¿Assetto Corsa abierto con UDP? Reintento en %d s..." % retry_delay)
                        self._last_fail_msg = time.time()
                    time.sleep(retry_delay)
                    retry_delay = min(5, retry_delay + 1)
                    continue
                retry_delay = 1
                print("  Conectado. Enviando SUBSCRIBE_UPDATE y esperando paquetes de telemetría...")
                conn.subscribe_update()
                try:
                    conn.receive_loop(packet_callback=self._push_packet)
                except Exception as e:
                    if self.running:
                        print("  Error en stream:", e)
                conn.stop()
                self.ac_connector = None
                if self.running:
                    print("  Reconectando en 1 s...")
                    time.sleep(1)
        finally:
            if self.ac_connector:
                self.ac_connector.stop()
            self.ac_connector = None
            self.stop()

    def get_next_packet(self):
        """Devuelve el siguiente paquete del buffer (lo consume el Parser)."""
        if self.ring_buffer:
            return self.ring_buffer.popleft()
        return None

    def stop(self):
        """Detiene el listener y cierra la conexión."""
        self.running = False
        if self.ac_connector:
            self.ac_connector.stop()
            self.ac_connector = None
        print("Listener detenido. Paquetes recibidos:", self.packet_count)
