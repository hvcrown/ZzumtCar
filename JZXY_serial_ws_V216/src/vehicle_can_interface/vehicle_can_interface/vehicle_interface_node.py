import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist
from std_msgs.msg import String
from vehicle_can_msg.msg import VehicleCommand, VehicleStatus
import json
import math
import os
from .can_driver import CanDriver
from .protocol import VehicleProtocol
import time


class VehicleInterfaceNode(Node):
    def __init__(self):
        super().__init__('vehicle_interface_node')
        
        # Parameters
        self.declare_parameter('can_channel', 'can0')
        self.declare_parameter('wheel_radius', 0.2) # meters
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
        
        self.current_status = VehicleStatus()

        # Components
        self.setup_can_interface()
        self.driver = CanDriver(channel=self.can_channel)
        self.protocol = VehicleProtocol()
        
        if not self.driver.connect():
            self.get_logger().error("Could not connect to CAN bus!")
            # We don't exit, just log, maybe it comes up later or is simulated
        
        # Publishers
        self.status_pub = self.create_publisher(VehicleStatus, '/vehicle/status', 10)

        # Subscribers
        self.create_subscription(Twist, '/cmd_vel', self.cmd_vel_callback, 10)
        self.create_subscription(String, '/vehicle/cmd_aux', self.cmd_aux_callback, 10)
        self.create_subscription(VehicleCommand, '/vehicle/command', self.vehicle_command_callback, 10)
        
        # Timer for 50ms cycle (20Hz)
        self.create_timer(0.05, self.timer_callback)

        # Heartbeat Timer (20ms)
        self.create_timer(0.02, self.heartbeat_callback)
        
        # CAN Receive Timer (10ms)
        self.create_timer(0.01, self.check_can_messages)
        
        self.get_logger().info("Vehicle Interface Node Started")

    def setup_can_interface(self):
        try:
            self.get_logger().info("Setting up CAN interface...")
            # Use echo to pipe password to sudo -S
            # WARNING: Hardcoding password is not secure. Consider using sudoers file instead.
            password = 'nvidia' 
            os.system(f'echo {password} | sudo -S ip link set {self.can_channel} down')
            os.system(f'echo {password} | sudo -S ip link set {self.can_channel} type can bitrate 500000 restart-ms 1')
            os.system(f'echo {password} | sudo -S ip link set {self.can_channel} up')
            self.get_logger().info("CAN interface setup complete.")
            time.sleep(5)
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

    def vehicle_command_callback(self, msg):
        self.target_speed_rpm = msg.target_speed_rpm
        self.target_angle_deg = msg.target_steering_angle_deg
        self.brake_pct = msg.brake_pedal
        self.park_release = msg.parking_brake
        
        self.aux_state['pilo_model'] = msg.control_mode
        self.aux_state['headlamp'] = int(msg.headlamp)
        self.aux_state['left_net'] = int(msg.left_net_catch)
        self.aux_state['left_turn'] = int(msg.left_turn_light)
        self.aux_state['right_net'] = int(msg.right_net_catch)
        self.aux_state['right_turn'] = int(msg.right_turn_light)
        self.aux_state['shan_light'] = int(msg.flash_light)
        self.aux_state['stop_lamp'] = int(msg.brake_light)
        self.aux_state['jiting'] = int(msg.emergency_stop)
        self.aux_state['net_enable'] = int(msg.net_launch_enable)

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
        
        # Publish Status
        self.current_status.header.stamp = self.get_clock().now().to_msg()
        self.status_pub.publish(self.current_status)

    def check_can_messages(self):
        if not self.driver.bus:
            return
            
        try:
            # Non-blocking read
            msg = self.driver.bus.recv(timeout=0)
            while msg is not None:
                self.process_can_message(msg)
                msg = self.driver.bus.recv(timeout=0)
        except Exception:
            pass # Timeout or error

    def process_can_message(self, msg):
        if msg.arbitration_id == 0x701:
            data = self.protocol.unpack_fb1(msg.data)
            if data:
                self.current_status.current_speed_rpm = float(data['speed_rpm'])
                self.current_status.current_steering_angle_deg = float(data['angle_deg'])
                self.current_status.current_brake_pedal = int(data['brake_pct'])
                self.current_status.current_parking_brake = int(data['park_release'])
                
        elif msg.arbitration_id == 0x702:
            data = self.protocol.unpack_fb2(msg.data)
            if data:
                self.current_status.current_control_mode = int(data['control_mode'])
                self.current_status.headlamp_state = bool(data['headlamp'])
                self.current_status.left_net_state = bool(data['left_net'])
                self.current_status.left_turn_state = bool(data['left_turn'])
                self.current_status.right_net_state = bool(data['right_net'])
                self.current_status.right_turn_state = bool(data['right_turn'])
                self.current_status.flash_light_state = bool(data['flash_light'])
                self.current_status.brake_light_state = bool(data['brake_light'])
                self.current_status.emergency_stop_state = bool(data['emergency_stop'])
                self.current_status.net_launch_state = bool(data['net_enable'])
                
        elif msg.arbitration_id == 0x703:
            data = self.protocol.unpack_fb3(msg.data)
            if data:
                self.current_status.battery_voltage = float(data['voltage'])
                self.current_status.battery_current = float(data['current'])
                self.current_status.battery_soc = int(data['soc'])

def main(args=None):
    rclpy.init(args=args)
    node = VehicleInterfaceNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        node.get_logger().info("KeyboardInterrupt, shutting down...")
    finally:
        node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
