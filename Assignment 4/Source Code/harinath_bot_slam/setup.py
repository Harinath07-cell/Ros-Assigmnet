from glob import glob
from setuptools import setup

package_name = 'harinath_bot_slam'

setup(
    name=package_name,
    version='1.0.0',
    packages=[package_name],
    data_files=[
        ('share/ament_index/resource_index/packages', ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        ('share/' + package_name + '/launch', glob('launch/*.py')),
        ('share/' + package_name + '/config', glob('config/*.yaml')),
        ('share/' + package_name + '/rviz', glob('rviz/*.rviz')),
        ('share/' + package_name + '/maps', glob('maps/*')),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='Harinath',
    description='SLAM Toolbox mapping of the custom Gazebo world for the Harinath 2WD robot.',
    license='Apache-2.0',
    entry_points={'console_scripts': [
        'map_report = harinath_bot_slam.map_report:main',
        'map_odom_logger = harinath_bot_slam.map_odom_logger:main',
        'check_map_accuracy = harinath_bot_slam.check_map_accuracy:main',
    ]},
)
