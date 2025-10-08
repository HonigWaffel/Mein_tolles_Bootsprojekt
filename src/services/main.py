from services import config
from gui.display import Schiffsmonitor
from applications.parser import DataParser
# Optional: von drivers.read_bus import CANReader

def main():
    parser = DataParser(config)
    parser.start()

    # Optional: echte CAN-Daten
    # can_reader = CANReader(config, parser)
    # can_reader.start()

    app = Schiffsmonitor(config, parser)
    app.mainloop()

    parser.stop()
    # can_reader.stop() # falls CAN aktiv

if __name__ == "__main__":
    main()
