"""
Assetto Corsa UDP connector - Traducción directa del Java ACConnector (assetto-corsa/assetto-api-connector).
Mismo flujo: socket UDP cliente → send handshake (12 bytes, op 0) a gameHost:9996
→ receive handshake response → send SUBSCRIBE_UPDATE (op 1) → receive data update loop (packets 336 bytes).
"""

import socket
import struct
import threading
import time
import logging
from typing import Optional, Callable, Tuple

# Operation codes from Java OperationEnum
AC_OP_HANDSHAKE = 0
AC_OP_SUBSCRIBE_UPDATE = 1
AC_OP_SUBSCRIBE_SPOT = 2
AC_OP_DISMISS = 3

# Data update packet: 1 byte identifier + 3 padding + 4 byte size + 328 byte payload
AC_UPDATE_HEADER_SIZE = 8
AC_UPDATE_PAYLOAD_SIZE = 328
AC_UPDATE_PACKET_SIZE = AC_UPDATE_HEADER_SIZE + AC_UPDATE_PAYLOAD_SIZE

# Identifier must be 'a' (97)
AC_UPDATE_IDENTIFIER = ord('a')

logger = logging.getLogger(__name__)


def _read_uint32_le(data: bytes, offset: int) -> int:
    """Read unsigned int32 little-endian (Java ReaderUtils.readUInt32LE)."""
    return struct.unpack_from('<I', data, offset)[0]


def _read_float32(data: bytes, offset: int) -> float:
    """Read float32 little-endian (Java ReaderUtils.readFloat32)."""
    return struct.unpack_from('<f', data, offset)[0]


def _read_bool(byte_val: int) -> bool:
    """Read boolean (Java ReaderUtils.readBoolean)."""
    return byte_val != 0


def _read_4float32(data: bytes, offset: int) -> list:
    """Read 4 float32 (Java ReaderUtils.read4Float32)."""
    return list(struct.unpack_from('<4f', data, offset))


def _read_3float32(data: bytes, offset: int) -> list:
    """Read 3 float32 (Java ReaderUtils.read3Float32)."""
    return list(struct.unpack_from('<3f', data, offset))


def _read_string_utf16le(data: bytes, offset: int, max_len: int) -> str:
    """
    Read UTF-16LE string, stopping at first '%' (37) or end of range (Java ReaderUtils.readStringUTF16LE).
    """
    end = offset
    for i in range(max_len):
        if offset + i < len(data) and data[offset + i] == 37:
            end = offset + i
            break
        end = offset + i + 1
    length = min(end - offset, len(data) - offset, max_len)
    if length <= 0:
        return ""
    chunk = data[offset : offset + length]
    return chunk.decode('utf-16-le', errors='ignore').rstrip('\x00')


def parse_handshake_response(data: bytes) -> dict:
    """Parse handshake response: car, driver, track, config (UTF-16 LE at 0, 100, 208, 308)."""
    return {
        'car': _read_string_utf16le(data, 0, 100),
        'driver': _read_string_utf16le(data, 100, 100),
        'track': _read_string_utf16le(data, 208, 100),
        'track_config': _read_string_utf16le(data, 308, 100),
    }


def parse_data_update(data: bytes) -> dict:
    """
    Parse Assetto Corsa telemetry (same layout as Java readDataUpdate).
    - 336 bytes: 8-byte header + 328 payload → payload = data[8:336]
    - 328 bytes: 8-byte header + 320 body → payload = data[8:328] (el juego envía header + body)
    """
    if len(data) == AC_UPDATE_PACKET_SIZE:
        payload = data[AC_UPDATE_HEADER_SIZE:]  # 328 bytes
    elif len(data) == AC_UPDATE_PAYLOAD_SIZE:
        # Los 328 bytes son header (8) + body (320); el cuerpo empieza en 8
        payload = data[AC_UPDATE_HEADER_SIZE:]
    else:
        raise ValueError(f"Expected {AC_UPDATE_PACKET_SIZE} or {AC_UPDATE_PAYLOAD_SIZE} bytes, got {len(data)}")

    # Payload indices = Java buffer offset - 8
    return {
        'speed_kmh': _read_float32(payload, 0),   # Java 8
        'speed_mph': _read_float32(payload, 4),
        'speed_ms': _read_float32(payload, 8),
        'abs_enabled': _read_bool(payload[12]),   # Java 20
        'abs_in_action': _read_bool(payload[13]),
        'tc_in_action': _read_bool(payload[14]),
        'tc_enabled': _read_bool(payload[15]),
        'in_pit': _read_bool(payload[18]),        # Java 26
        'engine_limiter_on': _read_bool(payload[19]),
        'acc_g_vertical': _read_float32(payload, 20),   # Java 28
        'acc_g_horizontal': _read_float32(payload, 24),
        'acc_g_frontal': _read_float32(payload, 28),
        'lap_time': _read_uint32_le(payload, 32),
        'last_lap': _read_uint32_le(payload, 36),
        'best_lap': _read_uint32_le(payload, 40),
        'lap_count': _read_uint32_le(payload, 44),
        'gas': _read_float32(payload, 48),         # Java 56
        'brake': _read_float32(payload, 52),
        'clutch': _read_float32(payload, 56),
        'engine_rpm': _read_float32(payload, 60),  # Java 68
        'steer': _read_float32(payload, 64),
        'gear': _read_uint32_le(payload, 68),
        'cg_height': _read_float32(payload, 72),
        'wheel_angular_speed': _read_4float32(payload, 76),
        'slip_angle': _read_4float32(payload, 92),
        'slip_ratio': _read_4float32(payload, 124),
        'tyre_slip': _read_4float32(payload, 140),
        'car_position_normalized': _read_float32(payload, 300),  # Java 308
        'car_slope': _read_float32(payload, 304),
        'car_coordinates': _read_3float32(payload, 308),
    }


class ACConnector:
    """
    Client that connects to Assetto Corsa's UDP telemetry server (port 9996).
    Replicates the Java ACConnector handshake and data update flow.
    """

    def __init__(self, game_host: str = "127.0.0.1", game_port: int = 9996):
        self.game_host = game_host
        self.game_port = game_port
        self.socket: Optional[socket.socket] = None
        self.running = False
        self.connected = False
        self.handshake_info: Optional[dict] = None
        self._on_telemetry: Optional[Callable[[dict], None]] = None
        self._buffer = bytearray(1024)

    def set_on_telemetry(self, callback: Callable[[dict], None]):
        """Set callback called for each telemetry update (receives parsed dict)."""
        self._on_telemetry = callback

    def _send_handshake(self, operation: int) -> None:
        """Send 12-byte handshake: 3 x int32 LE. Official doc uses identifier=1, version=1; Java uses 0,0."""
        payload = struct.pack('<iii', 1, 1, operation)
        self.socket.sendto(payload, (self.game_host, self.game_port))

    def connect(self) -> bool:
        """
        Create socket and perform handshake. Returns True if handshake succeeded.
        """
        try:
            self.socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            self.socket.settimeout(3.0)  # Dar tiempo si el sistema está cargado (varios threads)
            # Client does not bind; we send to game and receive on ephemeral port

            logger.debug("Sending HANDSHAKE to Assetto Corsa...")
            self._send_handshake(AC_OP_HANDSHAKE)

            try:
                n, addr = self.socket.recvfrom_into(self._buffer)
            except socket.timeout:
                logger.warning("Handshake response timeout - is Assetto Corsa running with UDP enabled?")
                return False

            data = bytes(self._buffer[:n])
            self.handshake_info = parse_handshake_response(data)
            self.connected = True
            logger.info(
                "Assetto Corsa connected: car=%s driver=%s track=%s",
                self.handshake_info.get('car') or '?',
                self.handshake_info.get('driver') or '?',
                self.handshake_info.get('track') or '?',
            )
            return True
        except OSError as e:
            err = getattr(e, "winerror", None) or getattr(e, "errno", None)
            if err == 10054:  # WSAECONNRESET - puerto cerrado o nadie escucha
                logger.debug("Puerto %s:%s cerrado o no responde (10054)", self.game_host, self.game_port)
            else:
                logger.error("Connection error: %s", e)
            return False

    def subscribe_update(self) -> None:
        """Send SUBSCRIBE_UPDATE to start receiving telemetry stream."""
        self._send_handshake(AC_OP_SUBSCRIBE_UPDATE)
        logger.debug("SUBSCRIBE_UPDATE sent")

    def dismiss(self) -> None:
        """Send DISMISS and stop updates (optional, game may close stream)."""
        try:
            self._send_handshake(AC_OP_DISMISS)
        except Exception:
            pass

    def receive_loop(self, packet_callback: Optional[Callable[[bytes, float], None]] = None) -> None:
        """
        Low-latency loop: drain socket each cycle and only push the latest packet.
        Reduces delay by never processing stale packets.
        """
        self.running = True
        self.socket.settimeout(0.0)  # Non-blocking; we drain in a tight loop
        recv_count = 0
        push_count = 0

        while self.running and self.socket:
            last_data, last_ts = None, None
            try:
                while True:
                    try:
                        n, addr = self.socket.recvfrom_into(self._buffer)
                    except (socket.timeout, BlockingIOError, OSError):
                        break
                    data = bytes(self._buffer[:n])
                    ts = time.time()
                    recv_count += 1
                    if n == AC_UPDATE_PACKET_SIZE and data[0] == AC_UPDATE_IDENTIFIER and _read_uint32_le(data, 4) == AC_UPDATE_PAYLOAD_SIZE:
                        last_data, last_ts = data, ts
                    elif n == AC_UPDATE_PAYLOAD_SIZE:
                        last_data, last_ts = data, ts
                if last_data is not None:
                    push_count += 1
                    if packet_callback:
                        packet_callback(last_data, last_ts)
                    if self._on_telemetry:
                        try:
                            parsed = parse_data_update(last_data)
                            self._on_telemetry(parsed)
                        except Exception as e:
                            logger.debug("Parse error: %s", e)
                    if push_count <= 3 or push_count % 100 == 0:
                        print("  [AC] Telemetría #%s" % push_count)
            except Exception as e:
                if self.running:
                    print("  [AC] Error en receive_loop: %s" % e)
                    logger.error("Error receiving data: %s", e)
                break
            if last_data is None:
                time.sleep(0.001)

        self.connected = False

    def stop(self) -> None:
        """Stop receive loop and close socket."""
        self.running = False
        if self.socket:
            try:
                self.dismiss()
                self.socket.close()
            except Exception:
                pass
            self.socket = None
        logger.info("ACConnector stopped")
