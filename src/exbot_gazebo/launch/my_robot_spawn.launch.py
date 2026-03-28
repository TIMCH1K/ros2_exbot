import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.substitutions import LaunchConfiguration
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription, RegisterEventHandler, TimerAction
from launch.event_handlers import OnProcessExit
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch_ros.actions import Node

def generate_launch_description():
    use_sim_time = LaunchConfiguration('use_sim_time')
    x_pos = LaunchConfiguration('x_pos')
    y_pos = LaunchConfiguration('y_pos')
    Y_orient = LaunchConfiguration('Y_orient')

    declare_use_sim_time_arg = DeclareLaunchArgument(
        name='use_sim_time', default_value='true', description='Use simulation (Gazebo) clock if true'
    )
    declare_x_pos_arg = DeclareLaunchArgument(name='x_pos', default_value='0.0', description='Robot position (x)')
    declare_y_pos_arg = DeclareLaunchArgument(name='y_pos', default_value='0.0', description='Robot position (y)')
    declare_Y_orient_arg = DeclareLaunchArgument(name='Y_orient', default_value='0.0', description='Robot orientation (yaw)')
    declare_gz_laser_scan_frame_arg = DeclareLaunchArgument(
        name='gz_laser_scan_frame_id',
        default_value='my_robot/base_footprint/lidar',
        description='Scan frame_id from Gazebo',
    )
    gz_laser_scan_frame_id = LaunchConfiguration('gz_laser_scan_frame_id')

    robot_description_cmd = IncludeLaunchDescription(
        PythonLaunchDescriptionSource([os.path.join(get_package_share_directory('exbot_description'), 'launch', 'my_robot_description.launch.py')]),
        launch_arguments={'use_sim_time': use_sim_time}.items()
    )
    robot_controllers_cmd = IncludeLaunchDescription(
        PythonLaunchDescriptionSource([os.path.join(get_package_share_directory('exbot_control'), 'launch', 'my_robot_controllers.launch.py')]),
        launch_arguments={'use_sim_time': use_sim_time}.items()
    )
    spawn_entity_cmd = Node(
        package='ros_gz_sim', executable='create', name='urdf_spawner', output='screen',
        arguments=['-topic', '/robot_description', '-x', x_pos, '-y', y_pos, '-Y', Y_orient]
    )
    gazebo_ros_bridge_cmd = Node(
        package='ros_gz_bridge', executable='parameter_bridge', name='robot_ros_gz_bridge', output='screen',
        parameters=[{'config_file': os.path.join(get_package_share_directory('exbot_gazebo'), 'config', 'bridge.yaml')}]
    )
    gz_lidar_frame_to_urdf_cmd = Node(
        package='tf2_ros',
        executable='static_transform_publisher',
        name='gz_laser_scan_frame_to_lidar_link',
        output='log',
        arguments=[
            '--frame-id',
            'lidar_link',
            '--child-frame-id',
            gz_laser_scan_frame_id,
        ],
        parameters=[{'use_sim_time': use_sim_time}],
    )
    odom_tf_broadcaster_cmd = Node(
        package='exbot_control',
        executable='odom_tf_broadcaster.py',
        name='odom_tf_broadcaster',
        output='screen',
        parameters=[{
            'use_sim_time': use_sim_time,
            'odom_topic': '/gz_sim_odom',
            'odom_frame_id': 'odom',
            'base_frame_id': 'base_footprint',
            'use_child_frame_id': True,
            'publish_rate_hz': 30.0,
        }],
    )
    cmd_vel_bridge_cmd = Node(
        package='exbot_control',
        executable='cmd_vel_to_ackermann_reference.py',
        name='cmd_vel_to_ackermann_reference',
        output='screen',
        parameters=[{
            'use_sim_time': use_sim_time,
            'cmd_vel_topic': '/cmd_vel',
            'output_topic': '/ackermann_controller/reference',
            'frame_id': 'base_link',
        }],
    )
    delayed_robot_controllers = RegisterEventHandler(
        event_handler=OnProcessExit(
            target_action=spawn_entity_cmd,
            on_exit=[TimerAction(period=2.0, actions=[robot_controllers_cmd])],
        )
    )
    ld = LaunchDescription()
    ld.add_action(declare_use_sim_time_arg)
    ld.add_action(declare_x_pos_arg)
    ld.add_action(declare_y_pos_arg)
    ld.add_action(declare_Y_orient_arg)
    ld.add_action(declare_gz_laser_scan_frame_arg)
    ld.add_action(robot_description_cmd)
    ld.add_action(odom_tf_broadcaster_cmd)
    ld.add_action(cmd_vel_bridge_cmd)
    ld.add_action(spawn_entity_cmd)
    ld.add_action(delayed_robot_controllers)
    ld.add_action(gazebo_ros_bridge_cmd)
    ld.add_action(gz_lidar_frame_to_urdf_cmd)
    return ld
