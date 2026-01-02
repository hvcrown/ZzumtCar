#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from vehicle_can_msg.msg import VehicleCommand
import sys
import termios
import tty
import select
import time

class KeyboardController(Node):
    def __init__(self):
        super().__init__('keyboard_controller')
        self.publisher_ = self.create_publisher(VehicleCommand, '/vehicle/command', 10)
        self.timer = self.create_timer(0.05, self.timer_callback) # 20Hz
        
        # 车辆状态
        self.speed = 0.0
        self.angle = 0.0
        self.left_turn = False
        self.right_turn = False
        
        # 参数
        self.MAX_SPEED = 200.0 # RPM 
        self.MAX_ANGLE = 400.0 # Degrees
        
        # 响应参数
        self.ACCEL_RATE = 40.0 # RPM per loop
        self.DECEL_RATE = 20.0 # RPM per loop
        self.STEER_RATE = 80.0 # Deg per loop
        self.CENTER_RATE = 40.0 # Deg per loop
        
        self.last_key_time = 0.0
        self.key_timeout = 0.2
        self.current_key = None
        
        self.get_logger().info("键盘控制已启动！(组合键模式)")
        self.get_logger().info("由于终端无法检测同时按键，请使用以下组合键：")
        self.get_logger().info("  Q   W   E   (左前) (前) (右前)")
        self.get_logger().info("  A   S   D   (左原地) (刹车) (右原地)")
        self.get_logger().info("  Z   X   C   (左后) (后) (右后)")
        self.get_logger().info("按住按键移动，松开自动停止。")

    def get_key(self):
        if select.select([sys.stdin], [], [], 0)[0]:
            key = sys.stdin.read(1)
            return key.lower()
        return None

    def timer_callback(self):
        # 读取按键
        key = self.get_key()
        if key:
            self.current_key = key
            self.last_key_time = time.time()
            if key == 'q': # 退出
                # 这里为了避免和组合键Q冲突，改用ESC或Ctrl+C退出，或者检测特殊键
                # 但通常 teleop 用 q 退出。
                # 既然我们要用 qweasd，那退出键改为 '.' 或者保持 Ctrl+C
                pass
            if key == '\x03': # Ctrl+C
                rclpy.shutdown()
                sys.exit(0)
        
        # 检查按键超时 (松开)
        if time.time() - self.last_key_time > self.key_timeout:
            self.current_key = None

        # 目标状态计算
        target_speed = 0.0
        target_angle = 0.0
        
        k = self.current_key
        
        if k == 'w': # 前
            target_speed = self.MAX_SPEED
            target_angle = 0.0
        elif k == 'x': # 后
            target_speed = -self.MAX_SPEED
            target_angle = 0.0
        elif k == 'a': # 左 (原地?)
            target_speed = 0.0 # 或者给一点点速度？
            target_angle = self.MAX_ANGLE
        elif k == 'd': # 右
            target_speed = 0.0
            target_angle = -self.MAX_ANGLE
        elif k == 'q': # 左前
            target_speed = self.MAX_SPEED
            target_angle = self.MAX_ANGLE
        elif k == 'e': # 右前
            target_speed = self.MAX_SPEED
            target_angle = -self.MAX_ANGLE
        elif k == 'z': # 左后
            target_speed = -self.MAX_SPEED
            target_angle = self.MAX_ANGLE
        elif k == 'c': # 右后
            target_speed = -self.MAX_SPEED
            target_angle = -self.MAX_ANGLE
        elif k == 's' or k == ' ': # 刹车
            target_speed = 0.0
            target_angle = 0.0

        # 平滑控制逻辑 (逼近目标值)
        
        # 速度平滑
        if target_speed > self.speed:
            self.speed = min(target_speed, self.speed + self.ACCEL_RATE)
        elif target_speed < self.speed:
            self.speed = max(target_speed, self.speed - self.ACCEL_RATE)
            
        # 角度平滑
        if target_angle > self.angle:
            self.angle = min(target_angle, self.angle + self.STEER_RATE)
        elif target_angle < self.angle:
            self.angle = max(target_angle, self.angle - self.STEER_RATE)
            
        # 自动回中/减速逻辑 (当没有按键时，target是0，上面的逻辑会自动处理)
        # 但为了手感，松开按键时可能希望更快停下来？
        # 目前使用统一的 RATE，应该可以。

        # 转向灯逻辑
        if self.angle > 10:
            self.left_turn = True
            self.right_turn = False
        elif self.angle < -10:
            self.left_turn = False
            self.right_turn = True
        else:
            self.left_turn = False
            self.right_turn = False

        # 构建并发送消息
        msg = VehicleCommand()
        msg.target_speed_rpm = float(self.speed)
        msg.target_steering_angle_deg = float(self.angle)
        msg.control_mode = 1 # 自动模式
        msg.left_turn_light = self.left_turn
        msg.right_turn_light = self.right_turn
        
        self.publisher_.publish(msg)

def main(args=None):
    rclpy.init(args=args)
    
    settings = termios.tcgetattr(sys.stdin)
    
    try:
        tty.setcbreak(sys.stdin.fileno())
        node = KeyboardController()
        rclpy.spin(node)
    except Exception as e:
        print(e)
    finally:
        termios.tcsetattr(sys.stdin, termios.TCSADRAIN, settings)
        if rclpy.ok():
            rclpy.shutdown()

if __name__ == '__main__':
    main()

