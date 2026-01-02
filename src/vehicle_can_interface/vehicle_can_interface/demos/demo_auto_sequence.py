#!/usr/bin/env python3
"""Demo: automated sequence: forward -> right turn -> forward -> stop."""
import rclpy
from rclpy.node import Node
from vehicle_can_msg.msg import VehicleCommand, VehicleStatus


class AutoSequenceNode(Node):    
    def __init__(self):
        super().__init__('demo_auto_sequence')
        self.publisher_ = self.create_publisher(VehicleCommand, '/vehicle/command', 10)
        self.subscription = self.create_subscription(VehicleStatus, '/vehicle/status', self.status_callback, 10)
        self._steps = []
        self._timer = None

    def start(self):
        # define sequence: (rpm, angle_deg, duration)
        self._steps = [
            (80.0, 0.0, 3.0),  # forward 3s
            (0.0, -30.0, 2.0),  # right in-place 2s
            (60.0, 0.0, 2.0),  # forward 2s
        ]
        self._run_next_step()

    def _run_next_step(self):
        if not self._steps:
            self.get_logger().info('Sequence finished, publishing stop')
            stop_msg = VehicleCommand()
            stop_msg.target_speed_rpm = 0.0
            stop_msg.target_steering_angle_deg = 0.0
            stop_msg.control_mode = 1
            stop_msg.headlamp = False
            self.publisher_.publish(stop_msg)
            # end after short delay
            self.create_timer(1.0, lambda: rclpy.shutdown())
            return

        rpm, angle, duration = self._steps.pop(0)
        msg = VehicleCommand()
        msg.target_speed_rpm = float(rpm)
        msg.target_steering_angle_deg = float(angle)
        msg.control_mode = 1
        msg.headlamp = False
        self.get_logger().info(f'Publish Step -> RPM: {rpm}, Angle: {angle}, Duration: {duration}s')
        self.publisher_.publish(msg)
        # schedule next step after duration
        self._timer = self.create_timer(duration, self._on_step_timer)

    def _on_step_timer(self):
        try:
            if self._timer:
                self._timer.cancel()
        except Exception:
            pass
        self._run_next_step()

    def status_callback(self, msg: VehicleStatus):
        self.get_logger().info(
            f'Feedback -> Speed: {msg.current_speed_rpm:.1f} RPM, Angle: {msg.current_steering_angle_deg:.1f} Deg, '
            f'Mode: {msg.current_control_mode}, SOC: {msg.battery_soc}%'
        )


def main(args=None):
    rclpy.init(args=args)
    node = AutoSequenceNode()
    node.start()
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
