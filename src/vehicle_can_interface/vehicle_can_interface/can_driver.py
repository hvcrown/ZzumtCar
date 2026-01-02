import can
import logging

class CanDriver:
    def __init__(self, channel='can0', bustype='socketcan'):
        self.channel = channel
        self.bustype = bustype
        self.bus = None
        self.logger = logging.getLogger('CanDriver')

    def connect(self):
        try:
            # We assume the interface is already brought up by the node (ip link set up ...)
            self.bus = can.interface.Bus(channel=self.channel, bustype=self.bustype)
            self.logger.info(f"Connected to CAN bus: {self.channel}")
            return True
        except Exception as e:
            self.logger.error(f"Failed to connect to CAN bus: {e}")
            return False

    def send(self, arbitration_id, data, is_extended_id=False):
        if self.bus is None:
            self.logger.warning("CAN bus not connected, cannot send message")
            return False
        # Validate and normalize data to bytes-like (max 8 bytes for CAN)
        try:
            if isinstance(data, (list, tuple)):
                # ensure ints in 0-255
                data = bytearray([int(x) & 0xFF for x in data])
            elif isinstance(data, bytes):
                data = bytearray(data)
            elif isinstance(data, bytearray):
                pass
            else:
                # try to coerce single int or other types
                try:
                    data = bytearray([int(data) & 0xFF])
                except Exception:
                    self.logger.error(f"Invalid CAN data type: {type(data)}")
                    return False

            if len(data) > 8:
                self.logger.error(f"CAN data too long ({len(data)} bytes), max 8")
                return False

            msg = can.Message(arbitration_id=int(arbitration_id), data=data, is_extended_id=bool(is_extended_id))
            self.logger.debug(f"Sending CAN msg id=0x{arbitration_id:x} ext={is_extended_id} data={list(data)}")
            self.bus.send(msg)
            return True
        except Exception as e:
            # Log the full exception to aid debugging (can.CanError or other)
            self.logger.error(f"Message NOT sent: {e}")
            return False

    def shutdown(self):
        if self.bus:
            self.bus.shutdown()
            self.bus = None
