"""
Primitivas de sincronización para el proyecto PETR-LTD.
Implementación de semáforos según la definición del curso:
- wait(S): si S > 0 decrementa S; si no, suspende la hebra hasta que S > 0.
- post(S): incrementa S; si hay hebras suspendidas, despierta a una.
Las operaciones son atómicas. Uso: acceso exclusivo a recursos compartidos y sincronización.

Referencias: Dijkstra (años 60). Condiciones de error: interbloqueo (deadlock),
aplazamiento indefinido / inanición (starvation).
"""

import threading


class Semaphore:
    """
    Semáforo: entero no negativo actualizado sólo mediante wait y post.
    - wait(): decrementa el valor; si queda <= 0, suspende la hebra hasta que otra haga post().
    - post(): incrementa el valor; si había hebras suspendidas, despierta a una.
    Operaciones atómicas (indivisibles). El valor inicial debe ser >= 0.
    """

    def __init__(self, initial: int = 1):
        if initial < 0:
            raise ValueError("El valor inicial del semáforo debe ser >= 0")
        self._value = initial
        self._cond = threading.Condition()

    def wait(self) -> None:
        """
        wait(S): Si S > 0, disminuye S en 1. Si S <= 0, disminuye S en 1
        y suspende la hebra hasta que S > 0 (otra hebra hace post).
        Atómico.
        """
        with self._cond:
            self._value -= 1
            while self._value < 0:
                self._cond.wait()

    def post(self) -> None:
        """
        post(S) / signal(S): Incrementa S en 1. Si había hebras suspendidas
        en wait(), despierta a una. Atómico.
        """
        with self._cond:
            self._value += 1
            if self._value <= 0:
                self._cond.notify()

    def signal(self) -> None:
        """Alias de post (nomenclatura del curso)."""
        self.post()
