import struct

class VehicleProtocol:
    def __init__(self):
        pass

    def pack_req1(self, speed_rpm, angle_deg, brake_pct, park_release):
        """
        Pack APS_Req1 (0x581)
        
        :param speed_rpm: Vehicle speed in RPM (Forward +, Backward -)
        :param angle_deg: Steering angle in Degrees (Left +, Right -)
        :param brake_pct: Brake percentage (0-100)
        :param park_release: 1 = Release Parking, 0 = Parking
        """
        # APS_VehSpd_Req: 16 bits, Offset 32000
        # Range check: 0 to 65535 (after offset)
        # 速度
        speed_val = int(speed_rpm + 32000)
        speed_val = max(0, min(65535, speed_val))

        # APS_Angle_Req: 16 bits, Offset 400
        # Range check: 0 to 800 (after offset)
        # 角度
        angle_val = int(angle_deg + 400)
        angle_val = max(0, min(800, angle_val))

        # APS_Brake_Req: 8 bits
        # 刹车比例
        brake_val = int(brake_pct)
        brake_val = max(0, min(100, brake_val))

        # APS_Park_Req: 1 bit
        # 控制驻车
        park_val = 1 if park_release else 0

        # Packing
        # Byte 0-1: Speed (Intel/Little Endian)
        # Byte 2-3: Angle (Intel/Little Endian)
        # Byte 4: Brake
        # Byte 5: Park (Bit 0 of Byte 5)
        
        # struct format: <H H B B x x
        # H = unsigned short (2 bytes)
        # B = unsigned char (1 byte)
        # x = pad byte
        
        # However, Park is just bit 0 of Byte 5. The rest of Byte 5 is unused/reserved?
        # The image says Start Bit 40, Length 1. That is the first bit of the 6th byte (index 5).
        
        data = bytearray(8)
        struct.pack_into('<H', data, 0, speed_val)
        struct.pack_into('<H', data, 2, angle_val)
        struct.pack_into('<B', data, 4, brake_val)
        
        # Byte 5
        data[5] = park_val & 0x01
        
        return 0x581, data

    def pack_req2(self, 
                  pilo_model=1, 
                  headlamp=0, 
                  left_net=0, 
                  left_turn=0, 
                  right_net=0, 
                  right_turn=0, 
                  shan_light=0, 
                  stop_lamp=0, 
                  jiting=0, 
                  net_enable=0):
        """
        Pack APS_Req2 (0x582)
        """
        byte0 = 0
        if pilo_model: byte0 |= (1 << 0)
        if headlamp:   byte0 |= (1 << 1)
        if left_net:   byte0 |= (1 << 2)
        if left_turn:  byte0 |= (1 << 3)
        if right_net:  byte0 |= (1 << 4)
        if right_turn: byte0 |= (1 << 5)
        if shan_light: byte0 |= (1 << 6)
        if stop_lamp:  byte0 |= (1 << 7)

        byte1 = 0
        if jiting:     byte1 |= (1 << 0)
        if net_enable: byte1 |= (1 << 1)

        data = bytearray(8)
        data[0] = byte0
        data[1] = byte1
        
        return 0x582, data

    def unpack_fb1(self, data):
        """
        Unpack VCU_FB1 (0x701)
        Returns: dict with keys 'speed_rpm', 'angle_deg', 'brake_pct', 'park_release'
        """
        if len(data) < 8:
            return None
            
        # Big Endian per chassis_monitor.py
        raw_speed = struct.unpack('>H', data[0:2])[0]
        speed_rpm = raw_speed - 32000
        
        raw_angle = struct.unpack('>H', data[2:4])[0]
        angle_deg = raw_angle - 400
        
        brake_pct = data[4]
        
        # Park is bit 0 of byte 5
        park_release = (data[5] & 0x01)
        
        return {
            'speed_rpm': speed_rpm,
            'angle_deg': angle_deg,
            'brake_pct': brake_pct,
            'park_release': park_release
        }

    def unpack_fb2(self, data):
        """
        Unpack VCU_FB2 (0x702)
        Returns: dict with keys matching VehicleStatus msg fields
        """
        if len(data) < 8:
            return None
            
        byte0 = data[0]
        byte1 = data[1]
        
        return {
            'control_mode': (byte0 >> 0) & 1,
            'headlamp': (byte0 >> 1) & 1,
            'left_net': (byte0 >> 2) & 1,
            'left_turn': (byte0 >> 3) & 1,
            'right_net': (byte0 >> 4) & 1,
            'right_turn': (byte0 >> 5) & 1,
            'flash_light': (byte0 >> 6) & 1,
            'brake_light': (byte0 >> 7) & 1,
            'emergency_stop': (byte1 >> 0) & 1, # Assuming mirror of 582
            'net_enable': (byte1 >> 1) & 1
        }

    def unpack_fb3(self, data):
        """
        Unpack VCU_FB3 (0x703)
        """
        if len(data) < 8:
            return None
            
        raw_voltage = struct.unpack('>H', data[0:2])[0]
        voltage = raw_voltage * 0.1
        
        raw_current = struct.unpack('>H', data[2:4])[0]
        current = raw_current * 0.1
        
        # soc = data[4]
        raw_soc = struct.unpack('>H', data[4:6])[0]
        soc = raw_soc * 0.1
        
        return {
            'voltage': voltage,
            'current': current,
            'soc': soc
        }
