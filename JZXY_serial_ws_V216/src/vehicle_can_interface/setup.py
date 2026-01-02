from setuptools import find_packages, setup

package_name = 'vehicle_can_interface'

setup(
    name=package_name,
    version='0.0.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        ('share/' + package_name + '/launch', ['launch/vehicle_interface.launch.py']),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='nvidia',
    maintainer_email='nvidia@todo.todo',
    description='TODO: Package description',
    license='TODO: License declaration',
    extras_require={
        'test': [
            'pytest',
        ],
    },
    entry_points={
        'console_scripts': [
            'vehicle_interface = vehicle_can_interface.vehicle_interface_node:main',
            'keyboard_control = vehicle_can_interface.keyboard_control:main',
            'simple_control_demo = vehicle_can_interface.simple_control_demo:main',
        ],
    },
)
