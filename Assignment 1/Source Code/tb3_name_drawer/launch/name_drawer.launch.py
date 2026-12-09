"""Runs the HARINATH name-drawing node against a running TurtleBot3 (sim or real)."""
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def generate_launch_description():
    args = ['name', 'letter_width', 'letter_height', 'gap', 'linear_speed', 'csv_path']
    defaults = ['HARINATH', '0.5', '1.0', '0.3', '0.20', '/home/vboxuser/name_drawer_trajectory.csv']
    return LaunchDescription(
        [DeclareLaunchArgument(a, default_value=d) for a, d in zip(args, defaults)] + [
            Node(package='tb3_name_drawer', executable='name_drawer', name='name_drawer',
                 output='screen', emulate_tty=True,
                 parameters=[{
                     'name': LaunchConfiguration('name'),
                     'letter_width': LaunchConfiguration('letter_width'),
                     'letter_height': LaunchConfiguration('letter_height'),
                     'gap': LaunchConfiguration('gap'),
                     'linear_speed': LaunchConfiguration('linear_speed'),
                     'csv_path': LaunchConfiguration('csv_path'),
                 }]),
        ])
