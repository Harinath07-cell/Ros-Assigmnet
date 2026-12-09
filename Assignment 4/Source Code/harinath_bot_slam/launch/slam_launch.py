"""Assignment 4: custom world + Harinath robot (Assignment 3) + SLAM Toolbox + RViz map view."""
import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, GroupAction, IncludeLaunchDescription
from launch.conditions import IfCondition
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def generate_launch_description():
    pkg = get_package_share_directory('harinath_bot_slam')
    gz_pkg = get_package_share_directory('harinath_bot_gazebo')

    return LaunchDescription([
        DeclareLaunchArgument('gui', default_value='true', description='Open the Gazebo client'),
        DeclareLaunchArgument('rviz', default_value='true'),
        DeclareLaunchArgument('slam_params_file',
                              default_value=os.path.join(pkg, 'config', 'slam_params.yaml')),

        # world, robot, sensors; RViz is started below with the SLAM layout instead.
        # Scoped group so the included rviz:=false does not override this file's 'rviz' argument.
        GroupAction([IncludeLaunchDescription(
            PythonLaunchDescriptionSource(
                os.path.join(gz_pkg, 'launch', 'spawn_robot_world.launch.py')),
            launch_arguments={'gui': LaunchConfiguration('gui'), 'rviz': 'false'}.items())]),

        Node(package='slam_toolbox', executable='async_slam_toolbox_node', name='slam_toolbox',
             output='screen',
             parameters=[LaunchConfiguration('slam_params_file'), {'use_sim_time': True}]),

        Node(package='rviz2', executable='rviz2', output='screen',
             condition=IfCondition(LaunchConfiguration('rviz')),
             arguments=['-d', os.path.join(pkg, 'rviz', 'slam.rviz')],
             parameters=[{'use_sim_time': True}]),
    ])
