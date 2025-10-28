import can
import threading
import time
import os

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
        while not os.path.exists("/sys/class/net/can0"):
            #print("Warte auf can0...")
            time.sleep(1)

        bus = can.interface.Bus(channel=self.channel, bustype='socketcan')
        #print("can0 bereit, lese Daten...")

        while self.running:
            msg = bus.recv(1.0)
            if msg is not None:
                self._handle_message(msg)
    """
        bus = can.interface.Bus(channel=self.channel, bustype='socketcan')
        while self.running:
            msg = bus.recv()
            if msg is not None:
                self._handle_message(msg)
            time.sleep(0.01)
    """

    def _handle_message(self, msg):
        # PGN aus der CAN-ID extrahieren
        pgn = (msg.arbitration_id >> 8) & 0x1FFFF
        data = msg.data  # bytearray mit 8 Bytes
        self.parser.update_from_can(pgn, data)

    def stop(self):
        self.running = False
