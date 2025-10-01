import tkinter as tk
import random
from datetime import datetime

class SpeedDisplay(tk.Tk):
    def __init__(self, config):
        super().__init__()

        # Fenster konfigurieren
        self.title("Schiffs-Display")
        self.configure(bg=config.BG_COLOR)

        # Hauptframe erstellen
        main_frame = tk.Frame(self, bg=config.BG_COLOR)
        main_frame.pack(fill='bboth', expand=True)

        # Oberer Bereich: Uhrzeit

        top_frame = tk.Frame(main_frame, bg=config_BG_COLOR)
        top_frame.pack(fill='x', padx=20, pady=10)

        # Uhrzeit-Feld

        self.time_label = tk.Label(
            top_frame,
            text="00:00:00",
            font=('Arial',16, 'bold'),
            fg=config.FG_COLOR_SPEED,
            bg=config.BG_COLOR,
            padx=15,
            pady=8,
            relief='raised', #Für 3D-Effekt 
            bd=2
    
        )
        self.time_label.pack(='left')

        # MITTLERER BEREICH: Geschwindigkeits-Anzeige (zentriert)
        center_frame = tk.Frame(main_frame, bg=config.BG_COLOR)
        center_frame.pack(fill='both', expand=True)


        # Label für Geschwindigkeit
        self.speed_label = tk.Label(
            self,
            text="0.0 kn",
            font=config.FONT_SPEED,
            fg=config.FG_COLOR_SPEED,
            bg=config.BG_COLOR
        )
        self.speed_label.pack(expand=True)

        # Update-Intervall & Datenquelle
        self.update_interval = config.UPDATE_INTERVAL_MS
        self.use_dummy_data = config.USE_DUMMY_DATA

        # Vollbild & Cursor
        if config.FULLSCREEN:
            self.attributes("-fullscreen", True)
        if config.HIDE_CURSOR:
            self.config(cursor="none")

        # Update starten
        self.update_speed()
        self.update_time()

def update_time(self):
        """Aktualisiert die Uhrzeit und das Datum"""
        now = datetime.now()
        
        # Uhrzeit formatieren (HH:MM:SS)
        current_time = now.strftime("%H:%M:%S")
        self.time_label.config(text=current_time)
        
        # Datum formatieren (TT.MM.JJJJ)
        current_date = now.strftime("%d.%m.%Y")
        self.date_label.config(text=current_date)
        
        # Nächstes Update in 1 Sekunde
        self.after(1000, self.update_time)

    def update_speed(self):
        if self.use_dummy_data:
            simulated_speed = round(random.uniform(0, 25), 1)
        else:
            simulated_speed = 0  # Hier später echte Daten

        self.speed_label.config(text=f"{simulated_speed} kn")
        self.after(self.update_interval, self.update_speed)

# 
