from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription
from launch_ros.actions import Node
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import PathJoinSubstitution, LaunchConfiguration
from ament_index_python.packages import get_package_share_directory
import os

def generate_launch_description():
    # Get the package share directory for jetson_pkg, slam_toolbox, and ydlidar_ros2_driver
    share_dir = get_package_share_directory('jetson_pkg')
    slam_dir = get_package_share_directory('jetson_pkg')  #slam_toolbox
    ydlidar_dir = get_package_share_directory('ydlidar_ros2_driver')

    # Declare use_sim_time argument
    use_sim_time = DeclareLaunchArgument(
        'use_sim_time',
        default_value='false',
        description='Use simulation (Gazebo) clock if true'
    )

    # Declare slam_config argument to pass the SLAM config file path
    slam_config = DeclareLaunchArgument(
        'slam_config',
        default_value=os.path.join(slam_dir, 'config', 'mapper_params_online_async.yaml'),
        description='Path to the SLAM configuration file'
    )

    # Joint state publisher node
    # joint_state_publisher_node = Node(
    #     package='joint_state_publisher',
    #     executable='joint_state_publisher',
    #     name='joint_state_publisher',
    #     parameters=[{'use_sim_time': LaunchConfiguration('use_sim_time')}],
    #     output='screen'
    # )

    # RViz node
    rviz_node = Node(
        package='rviz2',
        executable='rviz2',
        name='rviz2',
        output='screen',
        parameters=[{'use_sim_time': LaunchConfiguration('use_sim_time')}],
        arguments=['-d', os.path.join(share_dir, 'config', 'lidar_slam.rviz')],
    )

    # Odom publisher node
    odom_pub_node = Node(
        package='jetson_pkg',
        executable='cmd_to_odom',   #odom_publisher
        name='cmd_to_odom_node',  #odom_publisher_node
        output='screen',
        parameters=[{'use_sim_time': LaunchConfiguration('use_sim_time')}],  
    )

    # TF broadcaster node
    tf_broad_node = Node(
        package='jetson_pkg',
        executable='tf_try',
        name='tf_try_node',
        output='screen',
        parameters=[{'use_sim_time': LaunchConfiguration('use_sim_time')}],  
    )

    # SLAM toolbox launch inclusion
    slam_toolbox_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource([
            PathJoinSubstitution([slam_dir, 'launch', 'online_async_launch.py']) 
        ]),
        launch_arguments={
            'use_sim_time': LaunchConfiguration('use_sim_time'),
            'slam_config': LaunchConfiguration('slam_config')
        }.items()
    )

    # YDLIDAR launch inclusion
    ydlidar_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource([
            PathJoinSubstitution([ydlidar_dir, 'launch', 'ydlidar_launch.py'])  
        ]),
        launch_arguments={
            'use_sim_time': LaunchConfiguration('use_sim_time'),
        }.items()
    )

    # Return the launch description
    return LaunchDescription([
        use_sim_time,
        slam_config,  
        #joint_state_publisher_node,
        slam_toolbox_launch,
        rviz_node,
        odom_pub_node,
        tf_broad_node,
        ydlidar_launch 
    ])
