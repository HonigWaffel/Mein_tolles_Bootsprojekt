import random

class DataParser:
    def __init__(self):
        # Hier speichern wir die fertigen Werte für GUI
        self.speed = 0.0
        self.heading = 0.0
        self.depth = 0.0

    def update_from_can(self, msg):
        """
        Hier später echte NMEA2000-PGN dekodieren.
        msg.data enthält die Rohdaten.
        """
        # Dummy-Update für Test
        self.speed = round(random.uniform(0, 25), 1)
        self.heading = round(random.uniform(0, 360), 1)
        self.depth = round(random.uniform(0, 100), 1)
