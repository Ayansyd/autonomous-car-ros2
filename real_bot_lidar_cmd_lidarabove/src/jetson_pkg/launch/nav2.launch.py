from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription, TimerAction, DeclareLaunchArgument, SetEnvironmentVariable, LogInfo
from launch_ros.actions import Node
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import PathJoinSubstitution, LaunchConfiguration
from ament_index_python.packages import get_package_share_directory
import os
import xacro


def generate_launch_description():
    share_dir = get_package_share_directory('jetson_pkg')
    nav_dir = get_package_share_directory('nav2_bringup')
    ydlidar_dir = get_package_share_directory('ydlidar_ros2_driver')

    nav2_param_file_path = os.path.join(share_dir, 'config', 'nav2_params.yaml')

    # Declare the launch argument for the parameter file
    nav2_params_file_arg = DeclareLaunchArgument(
        'nav2_params_file',
        default_value=nav2_param_file_path,
        description='Full path to the ROS2 parameter file'
    )

    # Declare use_sim_time argument
    use_sim_time = DeclareLaunchArgument(
        'use_sim_time',
        default_value='false',
        description='Use simulation (Gazebo) clock if true'
    )

    joint_state_publisher_node = Node(
        package='joint_state_publisher',
        executable='joint_state_publisher',
        name='joint_state_publisher',
        parameters=[{'use_sim_time': LaunchConfiguration('use_sim_time')}]
    )

    # RViz
    rviz_node = Node(
        package='rviz2',
        executable='rviz2',
        name='rviz2',
        output='screen',
        parameters=[{'use_sim_time': LaunchConfiguration('use_sim_time')}],
        #arguments=['-d', os.path.join(share_dir, 'config', 'lidar.rviz')],
    )


    # Navigation2 stack
    nav2_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource([
            PathJoinSubstitution([nav_dir, 'launch', 'navigation_launch.py'])
        ]),
        launch_arguments={'use_sim_time': LaunchConfiguration('use_sim_time'),
                          'params_file': LaunchConfiguration('nav2_params_file') 
                         }.items()
    )

    # AMCL node
    amcl_node = Node(
        package='nav2_amcl',
        executable='amcl',
        name='amcl',
        parameters=[
            {'use_sim_time': False},
            {'base_frame_id': 'base_link'},
            {'params_file': nav2_param_file_path}
        ],
    )

    # Map server
    map_server_node = Node(
        package='nav2_map_server',
        executable='map_server',
        name='map_server',
        parameters=[
            {'yaml_filename': os.path.join(share_dir, 'config', 'map_smallbot.yaml')},
            {'use_sim_time': False}
        ],
    )

    # Run lifecycle_bringup commands
    lifecycle_map_server = Node(
        package='nav2_util',
        executable='lifecycle_bringup',
        name='lifecycle_map_server',
        arguments=['map_server'],
        output='screen'
    )

    lifecycle_amcl = Node(
        package='nav2_util',
        executable='lifecycle_bringup',
        name='lifecycle_amcl',
        arguments=['amcl'],
        output='screen'
    )


    # Odom publisher node
    odom_pub_node = Node(
        package='jetson_pkg',
        executable='cmd_to_odom',  #odom_publisher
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

    # YDLIDAR launch inclusion
    ydlidar_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource([
            PathJoinSubstitution([ydlidar_dir, 'launch', 'ydlidar_launch.py'])  
        ]),
        launch_arguments={
            'use_sim_time': LaunchConfiguration('use_sim_time'),
        }.items()
    )



    return LaunchDescription([
        nav2_params_file_arg,
        use_sim_time,
        joint_state_publisher_node,
        rviz_node,
        odom_pub_node,
        tf_broad_node,
        ydlidar_launch,
        nav2_launch,
        map_server_node,
        amcl_node,
        lifecycle_map_server,  
        lifecycle_amcl, 
    ])
