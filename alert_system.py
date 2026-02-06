"""
Sistema de alertas - Cola priorizada y envío al dashboard.
"""

import time
import queue
from dataclasses import dataclass, field
from config import ALERT_COOLDOWN


@dataclass(order=True)
class PrioritizedAlert:
    priority: int
    timestamp: float = field(compare=False)
    data: dict = field(compare=False)


class AlertSystem:
    def __init__(self):
        self.dashboard = None
        self.running = False
        self.alert_queue = queue.PriorityQueue(maxsize=10)
        self.alert_history = []
        self._last_alert_time = {}
        self._last_alert_msg = {}

    def set_dashboard(self, dashboard):
        self.dashboard = dashboard

    def add_alert(self, alert: dict):
        try:
            self.alert_queue.put(
                PrioritizedAlert(priority=alert.get('priority', 2), timestamp=time.time(), data=alert),
                timeout=0.001
            )
        except queue.Full:
            pass

    def get_alert_history(self):
        return list(self.alert_history)

    def start(self):
        self.running = True
        while self.running:
            try:
                alert_wrapper = self.alert_queue.get(timeout=0.1)
                alert = alert_wrapper.data
                msg = alert.get('message', '')
                now = time.time()
                last_time = self._last_alert_time.get(msg, 0)
                if now - last_time < ALERT_COOLDOWN and self._last_alert_msg.get(msg) == msg:
                    continue
                self._last_alert_time[msg] = now
                self._last_alert_msg[msg] = msg
                self.alert_history.append(alert)
                if self.dashboard:
                    self.dashboard.broadcast_alert(alert)
            except queue.Empty:
                continue
            except Exception as e:
                if self.running:
                    print(f"Alert system error: {e}")

    def stop(self):
        self.running = False
        print("Alert System detenido.")
