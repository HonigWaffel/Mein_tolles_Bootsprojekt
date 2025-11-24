# --- Display-Einstellungen ---
FULLSCREEN = True         # Vollbildmodus ein/aus
WINDOW_WIDTH = 800        # Fensterbreite (nur bei Fenstermodus)
WINDOW_HEIGHT = 480       # Fensterhöhe (nur bei Fenstermodus)
BG_COLOR = "black"        # Hintergrundfarbe
FG_COLOR_SPEED = "lime"   # Farbe für Geschwindigkeit
FONT_SPEED = ("Helvetica", 72)  # Schriftart für Geschwindigkeit

# --- Update-Intervalle ---
UPDATE_INTERVAL_MS = 100  # Aktualisierung alle X ms

# --- Dummy-Daten für Test ---
USE_DUMMY_DATA = False      # True = Zufallswerte, False = echte Daten aus CAN

# --- Cursor ---
HIDE_CURSOR = True         # Mauszeiger ausblenden

# --- CAN Einstellungen ---
CAN_ENABLED = True         # True = CAN aktivieren, False = komplett ignorieren
CAN_CHANNEL = "can0"       # "can0" auf Raspberry Pi
CAN_BITRATE = 250000       # Standard für NMEA2000
CAN_SOURCE_ADD = 30        # CAN Quelladresse
