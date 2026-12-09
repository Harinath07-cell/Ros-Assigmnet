"""Keyboard teleoperation in its own terminal window (the node needs a TTY for key input).

Keys: i forward, , backward, j turn left, l turn right, k stop, q/z speed up/down.
"""
import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch_ros.actions import Node


def generate_launch_description():
    params = os.path.join(get_package_share_directory('harinath_bot_gazebo'),
                          'config', 'teleop_params.yaml')
    return LaunchDescription([
        Node(package='teleop_twist_keyboard', executable='teleop_twist_keyboard',
             name='teleop_twist_keyboard', output='screen',
             prefix='gnome-terminal --wait --title=Teleop --',
             parameters=[params],
             remappings=[('cmd_vel', '/cmd_vel')]),
    ])
