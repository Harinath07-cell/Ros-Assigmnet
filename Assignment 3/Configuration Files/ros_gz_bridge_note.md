# ROS–Gazebo bridge configuration

No bridge configuration file is needed in this project. Gazebo **Classic 11** is used, and its
`gazebo_ros` plugins create ROS 2 publishers directly inside `gzserver`:

| Gazebo plugin | ROS 2 topic | Type |
|---|---|---|
| libgazebo_ros_ray_sensor.so | /scan | sensor_msgs/msg/LaserScan |
| libgazebo_ros_camera.so | /camera/image_raw, /camera/camera_info | sensor_msgs/msg/Image, CameraInfo |
| libgazebo_ros_diff_drive.so | /cmd_vel (sub), /odom, /tf | geometry_msgs/Twist, nav_msgs/Odometry |
| libgazebo_ros_joint_state_publisher.so | /joint_states | sensor_msgs/msg/JointState |
| libgazebo_ros_init.so / factory | /clock, /spawn_entity | rosgraph_msgs/Clock, gazebo_msgs/SpawnEntity |

A `ros_gz_bridge` YAML is only required with the newer Gazebo (Ignition / gz-sim).
