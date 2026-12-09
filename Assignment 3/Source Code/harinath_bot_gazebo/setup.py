from glob import glob
from setuptools import setup

package_name = 'harinath_bot_gazebo'

setup(
    name=package_name,
    version='1.0.0',
    packages=[package_name],
    data_files=[
        ('share/ament_index/resource_index/packages', ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        ('share/' + package_name + '/launch', glob('launch/*.launch.py')),
        ('share/' + package_name + '/worlds', glob('worlds/*.sdf')),
        ('share/' + package_name + '/urdf', glob('urdf/*.xacro')),
        ('share/' + package_name + '/config', glob('config/*.yaml')),
        ('share/' + package_name + '/rviz', glob('rviz/*.rviz')),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='Harinath',
    description='Custom Gazebo world, LiDAR and camera sensors and teleoperation for the Harinath 2WD robot.',
    license='Apache-2.0',
    entry_points={'console_scripts': [
        'sensor_report = harinath_bot_gazebo.sensor_report:main',
        'motion_logger = harinath_bot_gazebo.motion_logger:main',
    ]},
)
