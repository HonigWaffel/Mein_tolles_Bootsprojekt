import can
import threading
import time

class CANReader:
    def __init__(self, config, parser):
        self.channel = config.CAN_CHANNEL
        self.bitrate = config.CAN_BITRATE
        self.parser = parser
        self.running = False

    def start(self):
        self.running = True
        thread = threading.Thread(target=self._read_loop, daemon=True)
        thread.start()

    def _read_loop(self):
        bus = can.interface.Bus(channel=self.channel, bustype='socketcan')
        while self.running:
            msg = bus.recv()
            self.parser.update_from_can(msg)
            time.sleep(0.01)

    def stop(self):
        self.running = False
