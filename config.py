# config.py

# --- Signal K Server ---
# URL deines Signal K Servers (falls du später echte Daten einbinden willst)
SIGNALK_SERVER = "http://192.168.1.42:3000/signalk/v1/api/"

# --- Display-Einstellungen ---
FULLSCREEN = True         # Vollbildmodus ein/aus
WINDOW_WIDTH = 800        # Fensterbreite (nur bei Fenstermodus)
WINDOW_HEIGHT = 480       # Fensterhöhe (nur bei Fenstermodus)
BG_COLOR = "black"        # Hintergrundfarbe
FG_COLOR_SPEED = "lime"   # Farbe für Geschwindigkeit
FG_COLOR_HEADING = "cyan" # Farbe für Kurs/Heading
FONT_SPEED = ("Helvetica", 72)
FONT_HEADING = ("Helvetica", 48)

# --- Update-Intervalle ---
UPDATE_INTERVAL_MS = 1000 # Aktualisierung alle 1000ms = 1s

# --- Dummy-Daten für Test ---
USE_DUMMY_DATA = True     # True = Zufallswerte, False = Signal K
