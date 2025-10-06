import tkinter as tk
import random

class SpeedDisplay(tk.Tk):
    def __init__(self, config, parser=None):
        super().__init__()

        self.parser = parser

        # Fenster konfigurieren
        self.title("Schiffs-Display")
        self.configure(bg=config.BG_COLOR)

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

    def update_speed(self):
        if self.use_dummy_data or self.parser is None:
            simulated_speed = round(random.uniform(0, 25), 1)
        else:
            simulated_speed = self.parser.speed  # aktuelle Daten vom Parser

        self.speed_label.config(text=f"{simulated_speed:.1f} kn")
        self.after(self.update_interval, self.update_speed)
