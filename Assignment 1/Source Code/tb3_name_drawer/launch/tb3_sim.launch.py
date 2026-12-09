"""Gazebo empty world + TurtleBot3 Burger + RViz, ready for the HARINATH name drawer."""
import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import (AppendEnvironmentVariable, DeclareLaunchArgument,
                            IncludeLaunchDescription, SetEnvironmentVariable)
from launch.conditions import IfCondition
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def generate_launch_description():
    pkg = get_package_share_directory('tb3_name_drawer')
    tb3_gazebo = get_package_share_directory('turtlebot3_gazebo')
    gazebo_ros = get_package_share_directory('gazebo_ros')
    gui = LaunchConfiguration('gui')
    rviz = LaunchConfiguration('rviz')

    world = os.path.join(pkg, 'worlds', 'name_drawing.world')
    robot_sdf = os.path.join(pkg, 'models', 'turtlebot3_burger_fastacc', 'model.sdf')

    return LaunchDescription([
        DeclareLaunchArgument('gui', default_value='true', description='Open the Gazebo client'),
        DeclareLaunchArgument('rviz', default_value='true', description='Open RViz'),
        SetEnvironmentVariable('TURTLEBOT3_MODEL', 'burger'),
        # the online model database is unreachable and makes gzserver hang at startup;
        # every model used here is installed locally
        SetEnvironmentVariable('GAZEBO_MODEL_DATABASE_URI', ''),
        # Gazebo's own models (ground_plane, sun) and media must be on the paths explicitly:
        # with the model database disabled there is no fallback and the robot falls forever
        AppendEnvironmentVariable('GAZEBO_MODEL_PATH', '/usr/share/gazebo-11/models'),
        AppendEnvironmentVariable('GAZEBO_RESOURCE_PATH', '/usr/share/gazebo-11'),
        # the Burger SDF refers to meshes as model://turtlebot3_common/...
        AppendEnvironmentVariable('GAZEBO_MODEL_PATH', os.path.join(tb3_gazebo, 'models')),

        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(os.path.join(gazebo_ros, 'launch', 'gzserver.launch.py')),
            launch_arguments={'world': world}.items()),
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(os.path.join(gazebo_ros, 'launch', 'gzclient.launch.py')),
            condition=IfCondition(gui)),
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(
                os.path.join(tb3_gazebo, 'launch', 'robot_state_publisher.launch.py')),
            launch_arguments={'use_sim_time': 'true'}.items()),
        Node(package='gazebo_ros', executable='spawn_entity.py', output='screen',
             arguments=['-entity', 'burger', '-file', robot_sdf, '-x', '0', '-y', '0', '-z', '0.01']),

        Node(package='rviz2', executable='rviz2', name='rviz2', output='screen',
             arguments=['-d', os.path.join(pkg, 'rviz', 'name_drawer.rviz')],
             parameters=[{'use_sim_time': True}], condition=IfCondition(rviz)),
    ])
