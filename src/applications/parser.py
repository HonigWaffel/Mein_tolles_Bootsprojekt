import threading
import time
import random
from collections import deque
from services import config  # Konfiguration importieren
from drivers import read_bus
from collections import defaultdict
from drivers.write_bus import CANWriter


class DataParser:
    def __init__(self, config, can_writer = None):
        self.use_dummy = config.USE_DUMMY_DATA
        self.can_writer = can_writer

        # Aktuelle Werte
        self.speed      = 0.0
        self.maxspeed   = 0.0
        self.depth      = 0.0
        self.ap_wind_speed = 0.0
        self.ap_wind_dir   = 0.0
        self.log        = 0.0
        self.watertemp  = 0.0   # <-- hinzugefügt
        self.pitch      = 0.0
        self.roll       = 0.0
        self.last_log_nm    = 0.0
        self.last_trip_nm   = 0.0
        self.sw_trip    = 0.0 # Software Log


        # Puffer für geglättete Temperatur (rolling average)
        self.tempbuffer = deque(maxlen=5)
        # Fast-Packet Buffer (für mehrteilige Nachrichten)
        self.fp_buffer  = defaultdict(lambda: {"expected": None, "data": bytearray()})
    
            # --- SOFTWARE LOG ---
        self.last_speed_timestamp = None

        # Glättung für Speed
        self.speed_buffer = deque(maxlen=10)  # Glättung
        self.speed_smooth = 0.0

        # Speed/Distance-Historie für Durchschnittsgeschwindigkeit
        self.speed_history = deque()  # enthält (timestamp, software_log_nm)
        self.avg_speed_1h = 0.0


        self.logbuffer  = deque(maxlen=5)
        self.tripbuffer = deque(maxlen=5)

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
        self.log   = round(random.uniform(0, 100),2)

    def update_from_can(self, pgn, data):
        """Dekodiert CAN-Daten basierend auf PGN"""
        if pgn == 128259:  # Speed
            speed_raw   = int.from_bytes(data[1:3], byteorder='little', signed=False)
            speed_mps   = speed_raw / 100  # cm/s → m/s
            self.speed  = round(speed_mps * 1.94384, 2)  # → knots

            if self.speed > self.maxspeed:
                self.maxspeed = self.speed

            # --- SOFTWARE LOG: Speed glätten ---
            self.speed_buffer.append(self.speed)
            self.speed_smooth = sum(self.speed_buffer) / len(self.speed_buffer)

            # --- SOFTWARE LOG: Weg integrieren ---
            now = time.time()
            if self.last_speed_timestamp is not None:
                dt = now - self.last_speed_timestamp   # Sekunden
                self.sw_trip += self.speed_smooth * (dt / 3600.0)

            self.last_speed_timestamp = now

            # --- SOFTWARE LOG: Durchschnittsgeschwindigkeit berechnen ---
            # Neue Messung speichern
            self.speed_history.append((now, self.sw_trip))

            # Ältere Daten als 1h entfernen
            one_hour_ago = now - 3600
            while self.speed_history and self.speed_history[0][0] < one_hour_ago:
                self.speed_history.popleft()

            # Durchschnitt berechnen, wenn genügend Daten vorhanden
            if len(self.speed_history) > 1:
                t0, d0 = self.speed_history[0]
                t1, d1 = self.speed_history[-1]

                delta_d = max(0, d1 - d0)   # NM
                delta_t = t1 - t0           # Sekunden

                if delta_t > 0:
                    self.avg_speed_1h = round((delta_d / delta_t) * 3600.0, 2)
                else:
                    self.avg_speed_1h = 0.0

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

        elif pgn == 127257:  # Attitude
            # Bytes 2-3 → Pitch/Trim
            pitch_raw = int.from_bytes(data[3:5], byteorder='little', signed=True)
            # Bytes 4-5 → Roll/Heel
            roll_raw  = int.from_bytes(data[5:7], byteorder='little', signed=True)

            # Standard NMEA2000 Umrechnung: 0.0001 rad → Grad
            self.pitch = round(pitch_raw * 57.2958 * 0.0001, 1)
            self.roll = round(roll_raw   * 57.2958 * 0.0001, 1)

        elif pgn == 128275:  ## TODO keine Reverenz zum bestätigen, so nicht umsetzbar

            if (data[0] & 0xE0) == 0:  # Single-Frame
                raw_log  = self.read_variable_le_uint(bytes(data[1:5]))
                #raw_trip = self.read_variable_le_uint(bytes(data[5:9]))

                if raw_log is not None:
                    meters = raw_log / 10.0
                    nm = meters #* 0.000539957
                    self.last_log_nm = nm
                    self.logbuffer.append(nm)
                    self.log = round(sum(self.logbuffer)/len(self.logbuffer), 2)

                #if raw_trip is not None:
                #    meters = raw_trip / 10.0
                #    nm = meters * 0.000539957
                #    self.last_trip_nm = nm
                #    self.tripbuffer.append(nm)
                #   self.trip = round(sum(self.tripbuffer)/len(self.tripbuffer), 2)

            else:  # Fast-Packet
                seq_id = data[0] & 0xE0
                frame_index = data[0] & 0x1F
                buf = self.fp_buffer[seq_id]

                if frame_index == 0:
                    buf["expected"] = data[1]
                    buf["data"] = bytearray(data[2:])
                else:
                    buf["data"].extend(data[1:])

                # nur auswerten, wenn vollständige Payload vorhanden
                if buf["expected"] is not None and len(buf["data"]) >= buf["expected"]:
                    payload = buf["data"][:buf["expected"]]
                    del self.fp_buffer[seq_id]

                    raw_log  = self.read_variable_le_uint(payload[1:5])
                    #raw_trip = self.read_variable_le_uint(payload[5:9])

                    if raw_log is not None:
                        meters = raw_log / 10.0
                        nm = meters * 0.000539957
                        self.logbuffer.append(nm)
                        self.log = round(sum(self.logbuffer) / len(self.logbuffer), 2)
                    #if raw_trip is not None:
                    #    meters = raw_trip / 10.0
                    #    nm = meters * 0.000539957
                    #    self.tripbuffer.append(nm)
                    #    self.trip = round(sum(self.tripbuffer) / len(self.tripbuffer), 2)

        elif pgn == 130306: # appearend Wind
            wind_speed_raw  = int.from_bytes(data[0:2], byteorder='little', signed=False)
            wind_dir_raw    = int.from_bytes(data[2:4], byteorder='little', signed=False)

            # ---- Umrechnung ----
            # 1 m/s = 1.94384 Knoten
            self.ap_wind_speed = round(((wind_speed_raw * 0.01) * 1.94384),2)    # in Knoten
            # Richtung: 0.01° → Grad
            self.ap_wind_dir = round((wind_dir_raw * 0.01), 1)                   # in Grad

        else:
            # Unbekannter PGN → ignorieren
            pass
    
    def send_night_mode_inactiv(self):
        self.can_writer.send_message(2, 123451, b'\xFF\xFF\xFF\xFF')

    def send_night_mode_activ(self):
        self.can_writer.send_message(2, 123451, b'\x01\x01\x01\x01')
        
    def read_variable_le_uint(self, b: bytes):
        """
        Liest ein little-endian unsigned integer aus einem 4-Byte-Feld,
        berücksichtigt 0xFF-Füllbytes (NMEA2000 'not available' pattern).
        Rückgabe: integer oder None falls 'nicht verfügbar' (alle 0xFF).
        """
        if len(b) != 4:
            raise ValueError("Erwarte genau 4 Bytes")

        # Wenn alle Bytes 0xFF => ungültig
        if b == b'\xff\xff\xff\xff':
            return None

        # Finde das höchste Index, das NICHT 0xFF ist (von oben/High-Byte aus)
        last = 3
        while last >= 0 and b[last] == 0xFF:
            last -= 1

        if last < 0:
            return None

        valid = b[:last+1]  # nur die gültigen niederwertigen Bytes
        return int.from_bytes(valid, byteorder='little', signed=False)