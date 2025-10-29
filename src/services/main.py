from services               import config
from gui.display            import Schiffsmonitor
from applications.parser    import DataParser
from drivers.read_bus       import CANReader
from drivers.write_bus      import CANWriter

def main():

    # Init
    can_writer = CANWriter(config)
    parser = DataParser(config, can_writer = can_writer)
    can_reader = CANReader(config, parser)
    app = Schiffsmonitor(config, parser)

    # Run
    # CAN:
    if not config.USE_DUMMY_DATA:
        can_reader.start()
        can_writer.send_message(2, 123456, b'\x00\x01\x02\x03\x04\x05\x06\x07')
    else:
        parser.start_dummy()

    app.run()

    parser.stop()
    if can_reader:
        can_reader.stop()


if __name__ == "__main__":
    main()
