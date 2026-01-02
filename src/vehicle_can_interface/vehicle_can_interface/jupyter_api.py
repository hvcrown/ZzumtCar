import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist
from std_msgs.msg import String
import json
import threading
import time

class VehicleClient(Node):
    def __init__(self):
        super().__init__('jupyter_vehicle_client')
        self.pub_vel = self.create_publisher(Twist, '/cmd_vel', 10)
        self.pub_aux = self.create_publisher(String, '/vehicle/cmd_aux', 10)
        
    def send_speed_angle(self, speed_mps, angle_rad):
        msg = Twist()
        msg.linear.x = float(speed_mps)
        msg.angular.z = float(angle_rad)
        self.pub_vel.publish(msg)
        
    def send_aux(self, **kwargs):
        """
        Send aux commands.
        Usage: client.send_aux(headlamp=1, left_turn=1)
        """
        msg = String()
        msg.data = json.dumps(kwargs)
        self.pub_aux.publish(msg)

class VehicleController:
    """
    High-level interface for Jupyter Notebooks.
    """
    def __init__(self):
        if not rclpy.ok():
            rclpy.init()
        
        self.node = VehicleClient()
        self.thread = threading.Thread(target=rclpy.spin, args=(self.node,), daemon=True)
        self.thread.start()
        time.sleep(1) # Wait for connection
        
    def drive(self, speed, steering_angle):
        """
        :param speed: Speed in m/s
        :param steering_angle: Steering angle in radians
        """
        self.node.send_speed_angle(speed, steering_angle)
        
    def set_lights(self, headlamp=None, left_turn=None, right_turn=None, stop_lamp=None):
        cmd = {}
        if headlamp is not None: cmd['headlamp'] = int(headlamp)
        if left_turn is not None: cmd['left_turn'] = int(left_turn)
        if right_turn is not None: cmd['right_turn'] = int(right_turn)
        if stop_lamp is not None: cmd['stop_lamp'] = int(stop_lamp)
        if cmd:
            self.node.send_aux(**cmd)
            
    def set_brake(self, brake_pct):
        self.node.send_aux(brake=brake_pct)
        
    def set_park(self, park_release):
        """
        :param park_release: 1 = Release, 0 = Park
        """
        self.node.send_aux(park=park_release)

    def stop(self):
        self.drive(0, 0)
        self.set_brake(100)
