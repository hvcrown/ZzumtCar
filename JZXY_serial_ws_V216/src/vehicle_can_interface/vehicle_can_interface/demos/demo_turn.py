#!/usr/bin/env python3
"""Demo: publish a turn command (in-place) then stop."""
import rclpy
from rclpy.node import Node
from vehicle_can_msg.msg import VehicleCommand, VehicleStatus


class TurnNode(Node):
    def __init__(self):
        super().__init__('demo_turn')
        self.publisher_ = self.create_publisher(VehicleCommand, '/vehicle/command', 10)
        self.subscription = self.create_subscription(VehicleStatus, '/vehicle/status', self.status_callback, 10)
        self._timer = None
        self._stopped = False

    def start(self, steering_deg: float = 30.0, duration: float = 2.0):
        # in-place turn: keep speed 0, set steering angle
        msg = VehicleCommand()
        msg.target_speed_rpm = 0.0
        msg.target_steering_angle_deg = float(steering_deg)
        msg.control_mode = 1
        msg.headlamp = False
        self.get_logger().info(f'Publish Turn -> Angle {msg.target_steering_angle_deg} deg')
        self.publisher_.publish(msg)
        self._timer = self.create_timer(duration, self._stop_cb)

    def _stop_cb(self):
        if self._stopped:
            return
        stop_msg = VehicleCommand()
        stop_msg.target_speed_rpm = 0.0
        stop_msg.target_steering_angle_deg = 0.0
        stop_msg.control_mode = 1
        stop_msg.headlamp = False
        self.get_logger().info('Publish Stop')
        self.publisher_.publish(stop_msg)
        self._stopped = True
        try:
            self._timer.cancel()
        except Exception:
            pass
        self.create_timer(1.0, lambda: rclpy.shutdown())

    def status_callback(self, msg: VehicleStatus):
        self.get_logger().info(
            f'Feedback -> Speed: {msg.current_speed_rpm:.1f} RPM, Angle: {msg.current_steering_angle_deg:.1f} Deg, '
            f'Mode: {msg.current_control_mode}, SOC: {msg.battery_soc}%'
        )


def main(args=None):
    rclpy.init(args=args)
    node = TurnNode()
    node.start(steering_deg=30.0, duration=2.0)
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        try:
            node.destroy_node()
        except Exception:
            pass
        rclpy.shutdown()


if __name__ == '__main__':
    main()
