from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def generate_launch_description():
    use_sim_time = LaunchConfiguration('use_sim_time', default='true')

    bridge = Node(
        package='ros_gz_bridge',
        executable='parameter_bridge',
        parameters=[{'use_sim_time': use_sim_time}],
        arguments=[
            # Velocity command (ROS2 -> IGN)
            # '/cmd_vel@geometry_msgs/msg/Twist]ignition.msgs.Twist',
            # '/diff_drive_base_controller/cmd_vel_unstamped@geometry_msgs/msg/Twist]ignition.msgs.Twist',
            '/joint_group_velocity_controller/commands@std_msgs/msg/Float64MultiArray]ignition.msgs.Double_V',
            # Odometry (IGN -> ROS2)
            '/odom@nav_msgs/msg/Odometry[ignition.msgs.Odometry',
            # TF (IGN -> ROS2)
            '/odom/tf@tf2_msgs/msg/TFMessage[ignition.msgs.Pose_V',
            # Clock (IGN -> ROS2)
            '/clock@rosgraph_msgs/msg/Clock[ignition.msgs.Clock',
            # Joint states (IGN -> ROS2)
            '/joint_states@sensor_msgs/msg/JointState[ignition.msgs.Model',
            # Lidar (IGN -> ROS2)
            '/scan@sensor_msgs/msg/LaserScan[ignition.msgs.LaserScan',
            '/scan/points@sensor_msgs/msg/PointCloud2[ignition.msgs.PointCloudPacked',  # if you are using Lidar
            # Map (IGN -> ROS2)
            '/map@nav_msgs/msg/OccupancyGrid[ignition.msgs.OccupancyGrid',  # newly added- anisha, 20/11/2024
            # IMU (IGN -> ROS2)
            '/imu@sensor_msgs/msg/Imu[ignition.msgs.IMU',
            # Camera (IGN -> ROS2)
            '/camera/rgb/image_raw@sensor_msgs/msg/Image@ignition.msgs.Image',
            '/camera/rgb/camera_info@sensor_msgs/msg/CameraInfo[ignition.msgs.CameraInfo',
            '/camera/points@sensor_msgs/msg/PointCloud2[ignition.msgs.PointCloudPacked',
        ],
        remappings=[
            ("/odom/tf", "tf"),
        ],
        output='screen'
    )

    relay = Node(
        package='topic_tools',
        executable='relay',
        name='cmd_vel_relay',
        arguments=['/cmd_vel', '/diff_drive_base_controller/cmd_vel_unstamped'],
        parameters=[{'use_sim_time': use_sim_time}],
        output='screen'
    )

    return LaunchDescription([
        bridge,
        relay,
        DeclareLaunchArgument(
            'use_sim_time',
            default_value='true',
            description='Use simulation (Gazebo) clock if true'),
    ])
