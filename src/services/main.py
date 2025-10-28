from services               import config
from gui.display            import SpeedDisplay
from applications.parser    import DataParser
from drivers.read_bus       import CANReader
from drivers.write_bus      import CANWriter

def main():
    parser = DataParser(config)

    if not config.USE_DUMMY_DATA:
        can_reader = CANReader(config, parser)
        can_reader.start()
    else:
        parser.start_dummy()

    gui = SpeedDisplay(config, parser)
    gui.mainloop()

    parser.stop()
    can_reader.stop() # falls CAN aktiv

if __name__ == "__main__":
    main()
