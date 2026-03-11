from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription, TimerAction, DeclareLaunchArgument, SetEnvironmentVariable
from launch_ros.actions import Node
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import PathJoinSubstitution, LaunchConfiguration
from ament_index_python.packages import get_package_share_directory
import os
import xacro

def generate_launch_description():
    share_dir = get_package_share_directory('new_four_diff_drive_description')

    # Path to the URDF file
    urdf_path = os.path.join(share_dir, 'urdf', 'four_diff_drive.xacro')
    robot_description_config = xacro.process_file(urdf_path)
    urdf_content = robot_description_config.toxml()

    world_name = LaunchConfiguration('world_name', default='four_diff_drive_world')

    ign_resource_path = SetEnvironmentVariable(
        name='IGN_GAZEBO_RESOURCE_PATH', value=[
            os.path.join("/opt/ros/humble", "share"),
            ":" + os.path.join(get_package_share_directory('new_four_diff_drive_description'), "models")
        ]
    )

    rviz_config_dir = os.path.join(
        get_package_share_directory('nav2_bringup'),
        'rviz',
        'nav2_default_view.rviz')

    use_sim_time = DeclareLaunchArgument(
        'use_sim_time',
        default_value='true',
        description='Use simulation (Gazebo) clock if true'
    )

    robot_state_publisher_node = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        name='robot_state_publisher',
        parameters=[{'robot_description': urdf_content, 'use_sim_time': LaunchConfiguration('use_sim_time')}]
    )

    joint_state_publisher_node = Node(
        package='joint_state_publisher',
        executable='joint_state_publisher',
        name='joint_state_publisher',
        parameters=[{'use_sim_time': LaunchConfiguration('use_sim_time')}]
    )
    
    world_only = os.path.join(get_package_share_directory('new_four_diff_drive_description'), "models", "worlds", "my_world_remade.sdf")
    ign_gazebo_server = IncludeLaunchDescription(
        PythonLaunchDescriptionSource([
            PathJoinSubstitution([
                get_package_share_directory('ros_ign_gazebo'),
                'launch',
                'ign_gazebo.launch.py'
            ])
        ]),
        launch_arguments={
            'paused': 'false',
            'use_sim_time': LaunchConfiguration('use_sim_time'),
            'gz_args': '-r -v 3 '  + world_only,
        }.items()
    )

    spawn_entity_service = Node(
        package='ros_gz_sim',
        executable='create',
        name='spawn_entity',
        arguments=[
            '-entity', 'urdf',
            '-string', urdf_content,
            '--name', 'four_diff_drive',
            '--z', '1.0'
        ],
        output='screen'
    )

    spawner_controller_node = TimerAction(
        period=1.0,
        actions=[
            Node(
                package='controller_manager',
                executable='spawner',
                arguments=['diff_drive_base_controller', 'joint_state_broadcaster'],
                output='screen'
            )
        ]
    )

    rviz_node = Node(
        package='rviz2',
        executable='rviz2',
        name='rviz2',
        output='screen',
        parameters=[{'use_sim_time': LaunchConfiguration('use_sim_time')}],
        arguments=['-d', rviz_config_dir],
    )

    map_server_node = Node(
        package='nav2_map_server',
        executable='map_server',
        name='map_server',
        parameters=[
            {'yaml_filename': '/home/iastpc/Ign_issac_ros-master/map.yaml', 'use_sim_time': True}
        ],
        output='screen'
    )

    amcl_node = Node(
        package='nav2_amcl',
        executable='amcl',
        name='amcl',
        parameters=[
            {'use_sim_time': True, 'base_frame_id': 'base_link'},
            {'params_file': '/home/iastpc/Ign_issac_ros-master/src/new_four_diff_drive_description/config/nav2_params.yaml'}
        ],
        output='screen'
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

    navigation_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource([
            PathJoinSubstitution([
                get_package_share_directory('nav2_bringup'),
                'launch',
                'navigation_launch.py'
            ])
        ]),
        launch_arguments={
            'use_sim_time': 'true',
            'params_file': '/home/iastpc/Ign_issac_ros-master/src/new_four_diff_drive_description/config/nav2_params.yaml'
        }.items()
    )

    return LaunchDescription([
        use_sim_time,
        robot_state_publisher_node,
        joint_state_publisher_node,
        ign_gazebo_server,
        ign_resource_path,
        spawn_entity_service,
        spawner_controller_node,
        rviz_node,
        map_server_node,
        amcl_node,
        lifecycle_map_server,  # Add lifecycle bringup for map_server
        lifecycle_amcl,  # Add lifecycle bringup for amcl
        navigation_launch,
        IncludeLaunchDescription(PythonLaunchDescriptionSource([share_dir + '/launch/ros_ign_bridge.launch.py']),
                                 launch_arguments={'use_sim_time': LaunchConfiguration('use_sim_time')}.items()
                                 ),
    ])
