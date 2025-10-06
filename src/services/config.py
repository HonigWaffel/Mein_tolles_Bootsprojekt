# --- Display-Einstellungen ---
FULLSCREEN = True         # Vollbildmodus ein/aus
WINDOW_WIDTH = 800        # Fensterbreite (nur bei Fenstermodus)
WINDOW_HEIGHT = 480       # Fensterhöhe (nur bei Fenstermodus)
BG_COLOR = "black"        # Hintergrundfarbe
FG_COLOR_SPEED = "lime"   # Farbe für Geschwindigkeit
FONT_SPEED = ("Helvetica", 72)  # Schriftart für Geschwindigkeit

# --- Update-Intervalle ---
UPDATE_INTERVAL_MS = 1000  # Aktualisierung alle 1000ms = 1s

# --- Dummy-Daten für Test ---
USE_DUMMY_DATA = True      # True = Zufallswerte, False = echte Daten aus CAN

# --- Cursor ---
HIDE_CURSOR = True         # Mauszeiger ausblenden

# --- CAN Einstellungen ---
CAN_ENABLED = False        # True = CAN aktivieren, False = komplett ignorieren
CAN_CHANNEL = "can0"       # "can0" auf Raspberry Pi
CAN_BITRATE = 250000       # Standard für NMEA2000
