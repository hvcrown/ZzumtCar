import can

class CanInterface:
    def __init__(self, channel='can0'):
        # 初始化 CAN 总线接口
        self.bus = can.interface.Bus(channel=channel, bustype='socketcan')

    def send_control_command(self, speed, steering_angle):
        """
        发送控制命令，例如前进、转向等
        """
        # 这里假设速度是一个字节，转向角度用两个字节
        msg = can.Message(
            arbitration_id=0x101,
            is_extended_id=False,
            data=[speed, steering_angle & 0xFF, (steering_angle >> 8) & 0xFF]
        )
        self.bus.send(msg)
        print(f"Sent command: speed={speed}, steering_angle={steering_angle}")

    def receive_feedback(self):
        """
        接收来自 CAN 总线的反馈消息
        """
        while True:
            msg = self.bus.recv()  # 阻塞，直到收到消息
            print(f"Received message: {msg}")
            return msg
