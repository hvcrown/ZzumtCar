#!/usr/bin/env python3
"""Demo: publish a forward command for a duration then publish stop."""
import rclpy
from rclpy.node import Node
from vehicle_can_msg.msg import VehicleCommand, VehicleStatus


class ForwardStopNode(Node):
    def __init__(self):
        super().__init__('demo_forward_stop')
        self.publisher_ = self.create_publisher(VehicleCommand, '/vehicle/command', 10)
        self.subscription = self.create_subscription(VehicleStatus, '/vehicle/status', self.status_callback, 10)
        self._timer = None
        self._stopped = False

    def start(self, forward_rpm: float = 100.0, duration: float = 5.0):
        msg = VehicleCommand()
        msg.target_speed_rpm = float(forward_rpm)
        msg.target_steering_angle_deg = 0.0
        msg.control_mode = 1
        msg.headlamp = False
        self.get_logger().info(f'Publish Forward -> {msg.target_speed_rpm} RPM')
        self.publisher_.publish(msg)
        # one-shot timer to stop after duration seconds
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
        # shutdown shortly after stop so the demo ends
        self.create_timer(1.0, lambda: rclpy.shutdown())

    def status_callback(self, msg: VehicleStatus):
        self.get_logger().info(
            f'Feedback -> Speed: {msg.current_speed_rpm:.1f} RPM, '
            f'Angle: {msg.current_steering_angle_deg:.1f} Deg, '
            f'Mode: {msg.current_control_mode}, SOC: {msg.battery_soc}%'
        )


def main(args=None):
    rclpy.init(args=args)
    node = ForwardStopNode()
    node.start(forward_rpm=100.0, duration=5.0)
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
