from launch import LaunchDescription
from launch_ros.actions import Node
import os


def generate_launch_description():
    return LaunchDescription([
        # CAN监听节点
        Node(
            package='can_sim_demo',
            executable='my_node',
            name='can_listener_node',
            output='screen',
            parameters=[
                {'use_sim_time': False}
            ]
        ),
        
        # 车辆接口节点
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
        ),
        
        # 键盘控制节点
        Node(
            package='vehicle_can_interface',
            executable='keyboard_control',
            name='keyboard_control_node',
            output='screen'
        ),
        
        # 串口通信节点
        Node(
            package='serial_demo',
            executable='serial_demo_node',
            name='serial_demo_node',
            output='screen',
            parameters=[
                {'port': '/dev/ttyUSB0'},  # 根据实际串口设备调整
                {'baud_rate': 115200}
            ]
        )
    ])