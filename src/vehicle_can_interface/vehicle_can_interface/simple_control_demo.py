import rclpy
from rclpy.node import Node
from vehicle_can_msg.msg import VehicleCommand, VehicleStatus
import time

class SimpleControlDemo(Node):
    def __init__(self):
        super().__init__('simple_control_demo')
        
        # 创建发布者：发布控制指令
        self.publisher_ = self.create_publisher(VehicleCommand, '/vehicle/command', 10)
        
        # 创建订阅者：监听车辆反馈
        self.subscription = self.create_subscription(
            VehicleStatus,
            '/vehicle/status',
            self.status_callback,
            10)
            
        # 定时器：每 0.1 秒发送一次控制指令 (10Hz)
        self.timer = self.create_timer(0.1, self.timer_callback)
        
        self.start_time = time.time()
        self.get_logger().info('Simple Control Demo Node Started')

    def status_callback(self, msg):
        # 打印接收到的车辆状态
        self.get_logger().info(
            f'Feedback -> Speed: {msg.current_speed_rpm:.1f} RPM, '
            f'Angle: {msg.current_steering_angle_deg:.1f} Deg, '
            f'Mode: {msg.current_control_mode}, '
            f'SOC: {msg.battery_soc}%'
        )

    def timer_callback(self):
        msg = VehicleCommand()
        
        # 计算运行时间
        elapsed = time.time() - self.start_time
        
        # 简单的控制逻辑演示：
        # 0-5秒: 加速直行
        # 5-10秒: 保持速度，左转
        # 10-15秒: 减速回正
        # 15秒后: 停车
        
        if elapsed < 5.0:
            msg.target_speed_rpm = 100.0  # 100 RPM
            msg.target_steering_angle_deg = 0.0
            msg.control_mode = 1 # 自动模式
            msg.headlamp = True # 打开大灯
            
        elif elapsed < 10.0:
            msg.target_speed_rpm = 100.0
            msg.target_steering_angle_deg = 30.0 # 左转 30度
            msg.control_mode = 1
            msg.left_turn_light = True # 左转向灯
            
        elif elapsed < 15.0:
            msg.target_speed_rpm = 50.0
            msg.target_steering_angle_deg = 0.0
            msg.control_mode = 1
            msg.right_turn_light = True # 右转向灯 (模拟回正过程中的信号)
            
        else:
            msg.target_speed_rpm = 0.0
            msg.target_steering_angle_deg = 0.0
            msg.control_mode = 1
            msg.brake_pedal = 50 # 刹车
            msg.emergency_stop = True # 停车
            
            if elapsed > 18.0:
                # 演示结束，退出
                self.get_logger().info('Demo finished, shutting down...')
                raise SystemExit

        self.publisher_.publish(msg)

def main(args=None):
    rclpy.init(args=args)
    
    try:
        node = SimpleControlDemo()
        rclpy.spin(node)
    except SystemExit:
        pass
    except Exception as e:
        print(e)
    finally:
        if rclpy.ok():
            rclpy.shutdown()

if __name__ == '__main__':
    main()
