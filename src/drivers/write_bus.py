import can
import sys

class CANWriter:
    def __init__(self, config):
        self.channel = config.CAN_CHANNEL
        self.bitrate = config.CAN_BITRATE
        self.bus = can.interface.Bus(channel=self.channel, bustype='socketcan')
        self.source_address = config.CAN_SOURCE_ADD


    def send_message(self, priority, pgn, data_bytes):
        # Versuche, Daten in gültige Bytes umzuwandeln
        if isinstance(data_bytes, int):

            # int -> 8 Bytes (CAN max. 8 Byte Payload)
            data_bytes = data_bytes.to_bytes(8, byteorder='little', signed=False)

        elif isinstance(data_bytes, list):

            # Liste von ints -> Bytes, prüfen ob Werte <= 255
            if not all(isinstance(x, int) and 0 <= x <= 255 for x in data_bytes):
                return
            data_bytes = bytes(data_bytes)

        elif isinstance(data_bytes, (bytes, bytearray)):
            # Bytes direkt verwenden
            pass
        else:
            # Unbekannter Typ
            return

        # Länge prüfen
        if len(data_bytes) > 8:
            return

        # CAN-Nachricht senden

        can_id = (priority << 26) | (pgn << 8) | self.source_address

        msg = can.Message(arbitration_id=can_id, data=data_bytes, is_extended_id=True)
        try:
            self.bus.send(msg)
            sys.stdout.write(f"CAN Send OK: ID={pgn}, Data={data_bytes.hex()}\n")
        except can.CanError as e:
            sys.stderr.write(f"CAN Send Error: {e}\n")

