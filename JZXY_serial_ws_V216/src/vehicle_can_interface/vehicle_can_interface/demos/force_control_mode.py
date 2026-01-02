#!/usr/bin/env python3
"""Continuously publish VehicleCommand with control_mode=1 for testing.

Usage:
  python3 force_control_mode.py [--rate N]
"""
import argparse
import rclpy
from rclpy.node import Node
from vehicle_can_msg.msg import VehicleCommand


class ForceControlModeNode(Node):
    def __init__(self, rate_hz: float = 2.0):
        super().__init__('force_control_mode')
        self.publisher_ = self.create_publisher(VehicleCommand, '/vehicle/command', 10)
        self.rate_hz = float(rate_hz)
        self.interval = 1.0 / max(0.1, self.rate_hz)
        self.get_logger().info(f'Force control_mode=1 publisher started at {self.rate_hz} Hz')
        self.create_timer(self.interval, self.publish_cmd)

    def publish_cmd(self):
        msg = VehicleCommand()
        # Keep other fields zero/safe; only set control_mode=1
        msg.target_speed_rpm = 0.0
        msg.target_steering_angle_deg = 0.0
        msg.control_mode = 1
        msg.headlamp = False
        self.publisher_.publish(msg)
        self.get_logger().debug('Published control_mode=1')


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--rate', type=float, default=2.0, help='Publish rate in Hz')
    args = parser.parse_args()

    rclpy.init()
    node = ForceControlModeNode(rate_hz=args.rate)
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
