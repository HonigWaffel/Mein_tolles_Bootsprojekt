from services               import config
from gui.display            import Schiffsmonitor
from applications.parser    import DataParser
from drivers.read_bus       import CANReader
from drivers.write_bus      import CANWriter
import logging, sys

logging.basicConfig(
    level=logging.DEBUG,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[
        logging.FileHandler("/home/Indy/display_debug.log"),
        logging.StreamHandler(sys.stdout)
    ]
)


def main():
    parser = DataParser(config)

    if not config.USE_DUMMY_DATA:
        can_reader = CANReader(config, parser)
        can_reader.start()

        can_writer =CANWriter(config)
        can_writer.send_message(123456, b'\x0\x01\x02\x03\x04\x05\x6\x7')
    else:
        parser.start_dummy()



    app = Schiffsmonitor(config, parser)
    app.run()

    parser.stop()
    if can_reader:
        can_reader.stop()


if __name__ == "__main__":
    main()
