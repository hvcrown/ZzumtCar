import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist
from std_msgs.msg import String
import json
import math
import os
from .can_driver import CanDriver
from .protocol import VehicleProtocol

class VehicleInterfaceNode(Node):
    def __init__(self):
        super().__init__('vehicle_interface_node')
        
        # Parameters
        self.declare_parameter('can_channel', 'can0')
        self.declare_parameter('wheel_radius', 0.3) # meters
        self.declare_parameter('reduction_ratio', 22.7)
        self.declare_parameter('steering_ratio', 1.0) # Steering wheel angle / Tire angle
        self.declare_parameter('max_steering_angle_deg', 400.0) # Max steering wheel angle in degrees
        
        self.can_channel = self.get_parameter('can_channel').get_parameter_value().string_value
        self.wheel_radius = self.get_parameter('wheel_radius').get_parameter_value().double_value
        self.reduction_ratio = self.get_parameter('reduction_ratio').get_parameter_value().double_value
        self.steering_ratio = self.get_parameter('steering_ratio').get_parameter_value().double_value
        
        # State
        self.target_speed_rpm = 0.0
        self.target_angle_deg = 0.0
        self.brake_pct = 0
        self.park_release = 1 # Default to release? Or Park? 1=Release.
        
        self.aux_state = {
            'pilo_model': 1,
            'headlamp': 0,
            'left_net': 0,
            'left_turn': 0,
            'right_net': 0,
            'right_turn': 0,
            'shan_light': 0,
            'stop_lamp': 0,
            'jiting': 0,
            'net_enable': 0
        }

        # Components
        self.setup_can_interface()
        self.driver = CanDriver(channel=self.can_channel)
        self.protocol = VehicleProtocol()
        
        if not self.driver.connect():
            self.get_logger().error("Could not connect to CAN bus!")
            # We don't exit, just log, maybe it comes up later or is simulated
        
        # Subscribers
        self.create_subscription(Twist, '/cmd_vel', self.cmd_vel_callback, 10)
        self.create_subscription(String, '/vehicle/cmd_aux', self.cmd_aux_callback, 10)
        
        # Timer for 50ms cycle (20Hz)
        self.create_timer(0.05, self.timer_callback)

        # Heartbeat Timer (20ms)
        self.create_timer(0.02, self.heartbeat_callback)
        
        self.get_logger().info("Vehicle Interface Node Started")

    def setup_can_interface(self):
        try:
            self.get_logger().info("Setting up CAN interface...")
            os.system(f'sudo ip link set {self.can_channel} down')
            os.system(f'sudo ip link set {self.can_channel} type can bitrate 500000 restart-ms 1')
            os.system(f'sudo ip link set {self.can_channel} up')
            self.get_logger().info("CAN interface setup complete.")
            
            # Send the initial message
            # 582#0100000000000000
            os.system(f'cansend {self.can_channel} 582#0100000000000000')
            self.get_logger().info("Sent initial CAN message.")
            
        except Exception as e:
            self.get_logger().error(f"Error setting up CAN interface: {e}")

    def heartbeat_callback(self):
        # Send heartbeat messages
        # ID: 0x18ef1101, Data: [0x00], Extended: True
        self.driver.send(0x18ef1101, [0x00], is_extended_id=True)
        # ID: 0x18ef1102, Data: [0x00], Extended: True
        self.driver.send(0x18ef1102, [0x00], is_extended_id=True)

    def cmd_vel_callback(self, msg):
        # Linear X (m/s) -> RPM
        # RPM = (v / (2 * pi * r)) * 60 * reduction_ratio
        v = msg.linear.x
        if self.wheel_radius > 0:
            wheel_rpm = (v / (2 * math.pi * self.wheel_radius)) * 60.0
            self.target_speed_rpm = wheel_rpm * self.reduction_ratio
        else:
            self.target_speed_rpm = 0.0
            
        # Angular Z (rad) -> Steering Angle (deg)
        # Assuming msg.angular.z is steering angle in radians
        tire_angle_deg = math.degrees(msg.angular.z)
        self.target_angle_deg = tire_angle_deg * self.steering_ratio
        
        # Simple logic: if speed is 0 and brake is not set, maybe set brake?
        # For now, manual brake control via aux or auto-brake if desired.
        # Let's implement a simple auto-brake if linear.x is 0? 
        # No, keep it manual or separate. But user might expect car to stop.
        # If v=0, RPM=0.
        
    def cmd_aux_callback(self, msg):
        try:
            data = json.loads(msg.data)
            # Update aux state
            for key in self.aux_state:
                if key in data:
                    self.aux_state[key] = int(data[key])
            
            # Also handle brake/park if in json
            if 'brake' in data:
                self.brake_pct = int(data['brake'])
            if 'park' in data:
                self.park_release = int(data['park'])
                
        except json.JSONDecodeError:
            self.get_logger().error("Invalid JSON in cmd_aux")

    def timer_callback(self):
        # Pack and send Req1
        id1, data1 = self.protocol.pack_req1(
            self.target_speed_rpm, 
            self.target_angle_deg, 
            self.brake_pct, 
            self.park_release
        )
        self.driver.send(id1, data1)
        
        # Pack and send Req2
        id2, data2 = self.protocol.pack_req2(**self.aux_state)
        self.driver.send(id2, data2)

def main(args=None):
    rclpy.init(args=args)
    node = VehicleInterfaceNode()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
