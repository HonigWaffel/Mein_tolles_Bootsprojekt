import can
import sys

class CANWriter:
    def __init__(self, config):
        self.channel = config.CAN_CHANNEL
        self.bitrate = config.CAN_BITRATE
        self.bus = can.interface.Bus(channel=self.channel, bustype='socketcan')

    def send_message(self, pgn, data_bytes):
        msg = can.Message(arbitration_id=pgn,
                          data=data_bytes,
                          is_extended_id=True)
        try:
            self.bus.send(msg)
        except can.CanError as e:
            sys.stderr.write(f"CAN Send Error: {e}\n")
