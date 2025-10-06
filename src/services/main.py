from services import config
from applications.parser import DataParser
from drivers.read_bus import CANReader
from gui.display import SpeedDisplay

def main():
    parser = DataParser()

    if config.CAN_ENABLED and not config.USE_DUMMY_DATA:
        reader = CANReader(config, parser)
        reader.start()
    else:
        print("CAN deaktiviert oder Dummy-Daten aktiv")

    # Display bleibt unverändert, bekommt nur config
    app = SpeedDisplay(config)
    
    # GUI läuft unabhängig, Parser läuft im Hintergrund
    app.mainloop()

    if config.CAN_ENABLED and not config.USE_DUMMY_DATA:
        reader.stop()

if __name__ == "__main__":
    main()
