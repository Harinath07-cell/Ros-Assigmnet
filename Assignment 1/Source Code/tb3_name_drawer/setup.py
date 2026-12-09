from glob import glob
from setuptools import setup

package_name = 'tb3_name_drawer'

setup(
    name=package_name,
    version='1.0.0',
    packages=[package_name],
    data_files=[
        ('share/ament_index/resource_index/packages', ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        ('share/' + package_name + '/launch', glob('launch/*.launch.py')),
        ('share/' + package_name + '/rviz', glob('rviz/*.rviz')),
        ('share/' + package_name + '/worlds', glob('worlds/*.world')),
        ('share/' + package_name + '/models/turtlebot3_burger_fastacc',
         glob('models/turtlebot3_burger_fastacc/*')),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='Harinath',
    description='Drives a TurtleBot3 so that its path writes HARINATH.',
    license='Apache-2.0',
    entry_points={'console_scripts': [
        'name_drawer = tb3_name_drawer.name_drawer:main',
        'plot_trajectory = tb3_name_drawer.plot_trajectory:main',
    ]},
)
