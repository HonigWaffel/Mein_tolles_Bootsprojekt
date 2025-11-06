import threading
import time
import random
from services import config  # Konfiguration importieren
from drivers import read_bus

class DataParser:
    def __init__(self, config):
        self.use_dummy = config.USE_DUMMY_DATA

        # Aktuelle Werte
        self.speed = 0.0
        self.depth = 0.0
        self.wind  = 0.0
        self.log   = 0.0

        self.running = False
        self.update_interval = config.UPDATE_INTERVAL_MS / 1000  # ms → sek

    def start_dummy(self):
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
            time.sleep(self.update_interval)


    def _update_dummy(self):
        """Erzeuge Zufallswerte für Test"""
        self.speed = round(random.uniform(0, 25), 2)   # 0-25 kn
        self.depth = round(random.uniform(0, 100), 2)  # 0-100 m
        self.wind  = round(random.uniform(0, 25), 2)
        self.log   = round(random.uniform(0, 100),2)

    def update_from_can(self, pgn, data):
        """Dekodiert CAN-Daten basierend auf PGN"""
        if pgn == 128259:  # Speed
            speed_raw   = int.from_bytes(data[1:3], byteorder='little', signed=False)
            speed_mps   = speed_raw / 100  # cm/s → m/s
            self.speed  = round(speed_mps * 1.94384, 2)  # → knots

        elif pgn == 128267:  # Depth
            # Bytes 1-2 enthalten Depth in cm
            depth_raw   = int.from_bytes(data[1:3], byteorder='little', signed=False)
            self.depth  = round(depth_raw / 100.0, 2)

        elif pgn == 130312:  # Water temperature
            temp_raw    = int.from_bytes(data[1:3], byteorder='little', signed=False)
            temp_kelvin = temp_raw / 100.0
            temp_celsius    = temp_kelvin - 273.15
            self.watertemp  = round(temp_celsius, 2)

        elif pgn == 127257:  # Attitude (Pitch and Roll)
            pitch_raw   = int.from_bytes(data[2:4], byteorder='little', signed=True)
            roll_raw    = int.from_bytes(data[4:6], byteorder='little', signed=True)
            # 0.0001 für die skalierung (über CAN nur int) 
            # # 180/pi = 57,2957795
            self.pitch  = round(pitch_raw * 0.0001 * 57.2958, 2)  # rad → deg 
            self.roll   = round(roll_raw  * 0.0001 * 57.2958, 2)  # rad → deg

        elif pgn == 128275:  # Logge / zurückgelegte Distanz
            logge_raw   = int.from_bytes(data[1:5], byteorder='little', signed=False)
            logge_m     = logge_raw / 100.0  # Wenn es in cm oder 1/100 m kommt, ggf. anpassen
            self.log    = round(logge_m * 0.000539957, 2)  # m → nautische Meilen

        else:
            # Unbekannter PGN → ignorieren
            pass
