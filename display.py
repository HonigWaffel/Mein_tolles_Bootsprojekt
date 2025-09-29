# import ----------------------------------------------------------------------
import tkinter as tk
import time
import random

# from ------------------------------------------------------------------------

from tkinter import Menu

# code ------------------------------------------------------------------------

class SpeedDisplay(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Schiffs-Display")
        self.configure(bg="black")

        self.speed_label = tk.Label(self, text="0.0 kn", font=("Helvetica", 72), fg="lime", bg="black")
        self.speed_label.pack(expand=True)

        # Update-Schleife starten
        self.update_speed()

    def update_speed(self):
        # Hier später echte Daten einfügen
        simulated_speed = round(random.uniform(0, 25), 1)
        self.speed_label.config(text=f"{simulated_speed} kn")

        # alle 1 Sekunde aktualisieren
        self.after(1000, self.update_speed)

if __name__ == "__main__":
    app = SpeedDisplay()
    app.attributes("-fullscreen", True)  # Vollbild, wie ein richtiges Instrument
    app.config(cursor="none")
    app.mainloop()
