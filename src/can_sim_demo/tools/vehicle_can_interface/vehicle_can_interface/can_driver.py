import can
import logging

class CanDriver:
    def __init__(self, channel='can0', bitrate=500000, bustype='socketcan'):
        self.channel = channel
        self.bitrate = bitrate
        self.bustype = bustype
        self.bus = None
        self.logger = logging.getLogger('CanDriver')

    def connect(self):
        try:
            self.bus = can.interface.Bus(channel=self.channel, bustype=self.bustype, bitrate=self.bitrate)
            self.logger.info(f"Connected to CAN bus: {self.channel}")
            return True
        except Exception as e:
            self.logger.error(f"Failed to connect to CAN bus: {e}")
            return False

    def send(self, arbitration_id, data, is_extended_id=False):
        if self.bus is None:
            self.logger.warning("CAN bus not connected, cannot send message")
            return False
        
        msg = can.Message(arbitration_id=arbitration_id, data=data, is_extended_id=is_extended_id)
        try:
            self.bus.send(msg)
            return True
        except can.CanError:
            self.logger.error("Message NOT sent")
            return False

    def shutdown(self):
        if self.bus:
            self.bus.shutdown()
            self.bus = None
