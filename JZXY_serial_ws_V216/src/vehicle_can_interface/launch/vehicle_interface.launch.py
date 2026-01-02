from launch import LaunchDescription
from launch_ros.actions import Node

def generate_launch_description():
    return LaunchDescription([
        Node(
            package='vehicle_can_interface',
            executable='vehicle_interface',
            name='vehicle_interface_node',
            output='screen',
            parameters=[
                {'can_channel': 'can0'},
                {'wheel_radius': 0.2},
                {'reduction_ratio': 22.7},
                {'steering_ratio': 1.0},
                {'max_steering_angle_deg': 400.0}
            ]
        )
    ])
