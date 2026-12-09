"""Starts turtlesim and the HARINATH name-drawing node together."""
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, TimerAction
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def generate_launch_description():
    name = LaunchConfiguration('name')
    return LaunchDescription([
        DeclareLaunchArgument('name', default_value='HARINATH'),
        Node(package='turtlesim', executable='turtlesim_node', name='turtlesim'),
        # give the turtlesim window a moment to open before drawing starts
        TimerAction(period=3.0, actions=[
            Node(package='name_drawer', executable='name_drawer', name='name_drawer',
                 output='screen', parameters=[{'name': name}]),
        ]),
    ])
