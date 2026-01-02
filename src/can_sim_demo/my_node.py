import rclpy
from rclpy.node import Node
from can_sim_demo.can_interface import CanInterface  # 引入封装好的 CAN 接口

class CanInterfaceNode(Node):
    def __init__(self):
        super().__init__('can_interface_node')
        self.get_logger().info('CAN Interface Node has been started.')
        
        # 创建 CAN 接口实例
        self.can_interface = CanInterface()

        # 启动控制命令发送（例如前进和转向）
        self.send_control_command(100, 30)  # 例如速度100，转向30度
        
        # 启动接收反馈
        self.receive_feedback()

    def send_control_command(self, speed, steering_angle):
        """发送控制命令（速度、转向）"""
        self.can_interface.send_control_command(speed, steering_angle)

    def receive_feedback(self):
        """接收反馈信息"""
        feedback = self.can_interface.receive_feedback()
        self.get_logger().info(f"Received feedback: {feedback}")

def main(args=None):
    rclpy.init(args=args)
    node = CanInterfaceNode()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
