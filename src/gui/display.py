import tkinter as tk

class SpeedDisplay(tk.Tk):
    def __init__(self, config, parser):
        super().__init__()

        self.parser = parser

        # Fenster konfigurieren
        self.title("Schiffs-Display")
        self.configure(bg=config.BG_COLOR)

        # Speed Label
        self.speed_label = tk.Label(
            self,
            text="0.0 kn",
            font=config.FONT_SPEED,
            fg=config.FG_COLOR_SPEED,
            bg=config.BG_COLOR
        )
        self.speed_label.grid(row=0, column=0, padx=20, pady=20, sticky="nsew")

        # Depth Label
        self.depth_label = tk.Label(
            self,
            text="0.00 m",
            font=config.FONT_SPEED,
            fg=config.FG_COLOR_SPEED,
            bg=config.BG_COLOR
        )
        self.depth_label.grid(row=0, column=1, padx=20, pady=20, sticky="nsew")

        # Grid-Layout expandieren lassen
        self.grid_columnconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # Vollbild & Cursor
        if config.FULLSCREEN:
            self.attributes("-fullscreen", True)
        if config.HIDE_CURSOR:
            self.config(cursor="none")

        # Update-Intervall
        self.update_interval = config.UPDATE_INTERVAL_MS / 1000

        # Update starten
        self.update_display()

    def update_display(self):
        # Werte vom Parser holen
        speed = getattr(self.parser, "speed", 0.0)
        depth = getattr(self.parser, "depth", 0.0)

        self.speed_label.config(text=f"{speed:.2f} kn")
        self.depth_label.config(text=f"{depth:.2f} m")

        # nach Intervall erneut aufrufen
        self.after(self.update_interval, self.update_display)
