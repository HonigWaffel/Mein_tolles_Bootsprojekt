import threading
import time
import random
from collections import deque
from services import config  # Konfiguration importieren
from drivers import read_bus

class DataParser:
    def __init__(self, config):
        self.use_dummy = config.USE_DUMMY_DATA

        # Aktuelle Werte
        self.speed      = 0.0
        self.depth      = 0.0
        self.wind       = 0.0
        self.log        = 0.0
        self.watertemp  = 0.0   # <-- hinzugefügt
        self.trip       = 0.0

        # Puffer für geglättete Temperatur (rolling average)
        self.tempbuffer = deque(maxlen=5)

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
            depth_raw   = int.from_bytes(data[1:3], byteorder='little', signed=False)
            self.depth  = round(depth_raw / 100.0, 2)

        elif pgn == 130316:  # Water temperature (Hersteller-proprietär)
            byte3 = data[3]
            byte4 = data[4]

            # 16-Bit Rohwert (Little Endian)
            raw16 = byte4 * 256 + byte3

            # Endgültige Formel (aus gemessenen Daten ermittelt):
            # T(°C) = 0.001008 * raw16 - 11.21
            temp_celsius = 0.001008 * raw16 - 11.21

            # Rolling-Average (Glättung)
            self.tempbuffer.append(temp_celsius)
            averaged = sum(self.tempbuffer) / len(self.tempbuffer)

            self.watertemp = round(averaged, 1)

        elif pgn == 127257:  # Attitude (Pitch and Roll)
            pitch_raw   = int.from_bytes(data[2:4], byteorder='little', signed=True)
            roll_raw    = int.from_bytes(data[4:6], byteorder='little', signed=True)
            self.pitch  = round(pitch_raw * 0.0001 * 57.2958, 2)  # rad → deg 
            self.roll   = round(roll_raw  * 0.0001 * 57.2958, 2)  # rad → deg

        elif pgn == 128275:  # Logge / zurückgelegte Distanz
            log_raw  = int.from_bytes(data[0:4], byteorder='little', signed=False)
            trip_raw = int.from_bytes(data[4:8], byteorder='little', signed=False)

            log_m  = log_raw / 10.0     # total distance in meters
            trip_m = trip_raw / 10.0    # trip distance in meters
            # Meter → Nautische Meilen
            self.log  = round(log_m * 0.000539957, 2)
            self.trip = round(trip_m * 0.000539957, 2)

        else:
            pass  # Unbekannter PGN → ignorieren
