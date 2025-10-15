import threading
import time
import random
from services import config  # Konfiguration importieren

class DataParser:
    def __init__(self, config):
        self.use_dummy = config.USE_DUMMY_DATA

        # Aktuelle Werte
        self.speed = 0.0
        self.depth = 0.0
        self.wind  = 0.0

        self.running = False
        self.update_interval = config.UPDATE_INTERVAL_MS / 1000  # ms → sek

    def start(self):
        """Starte den Hintergrundthread zum kontinuierlichen Aktualisieren"""
        self.running = True
        thread = threading.Thread(target=self._update_loop, daemon=True)
        thread.start()

    def stop(self):
        """Stoppe den Parser-Thread"""
        self.running = False

    def _update_loop(self):
        while self.running:
            if self.use_dummy:
                self._update_dummy()
            else:
                self._update_real()
            time.sleep(self.update_interval)

    def _update_dummy(self):
        """Erzeuge Zufallswerte für Test"""
        self.speed = round(random.uniform(0, 25), 2)   # 0-25 kn
        self.depth = round(random.uniform(0, 100), 2)  # 0-100 m
        self.wind  = round(random.uniform(0, 25), 2)

    def _update_real(self):
        """Hier später echte Daten vom CAN-Bus / Signal K lesen"""
        # Beispiel: self.speed = can_parser.get_speed()
        #          self.depth = can_parser.get_depth()
        pass
