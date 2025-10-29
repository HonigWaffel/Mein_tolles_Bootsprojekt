import can
import sys

class CANWriter:
    def __init__(self, config):
        self.channel = config.CAN_CHANNEL
        self.bitrate = config.CAN_BITRATE
        self.bus = can.interface.Bus(channel=self.channel, bustype='socketcan')

    """
    def send_message(self, pgn, data_bytes):
        msg = can.Message(arbitration_id=pgn,
                          data=data_bytes,
                          is_extended_id=True)
        try:
            self.bus.send(msg)
        except can.CanError as e:
            sys.stderr.write(f"CAN Send Error: {e}\n")
    """

    def send_message(self, pgn, data_bytes):
        # Versuche, Daten in gültige Bytes umzuwandeln
        if isinstance(data_bytes, int):
            # int → 8 Bytes (CAN max. 8 Byte Payload)
            data_bytes = data_bytes.to_bytes(8, byteorder='little', signed=False)
        elif isinstance(data_bytes, list):
            # Liste von ints → Bytes, prüfen ob Werte <= 255
            if not all(isinstance(x, int) and 0 <= x <= 255 for x in data_bytes):
                sys.stderr.write("CAN Send Error: Liste enthält ungültige Werte (müssen 0-255 sein)\n")
                return
            data_bytes = bytes(data_bytes)
        elif isinstance(data_bytes, (bytes, bytearray)):
            # Bytes direkt verwenden
            pass
        else:
            # Unbekannter Typ → Fehlermeldung und abbrechen
            sys.stderr.write(f"CAN Send Error: Ungültiger Datentyp ({type(data_bytes).__name__})\n")
            return

        # Länge prüfen
        if len(data_bytes) > 8:
            sys.stderr.write(f"CAN Send Error: Daten zu lang ({len(data_bytes)} Bytes, max. 8 erlaubt)\n")
            return

        # CAN-Nachricht senden
        msg = can.Message(arbitration_id=pgn, data=data_bytes, is_extended_id=True)
        try:
            self.bus.send(msg)
            sys.stdout.write(f"CAN Send OK: ID={pgn}, Data={data_bytes.hex()}\n")
        except can.CanError as e:
            sys.stderr.write(f"CAN Send Error: {e}\n")

