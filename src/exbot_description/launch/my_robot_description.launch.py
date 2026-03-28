import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.conditions import IfCondition
from launch.substitutions import LaunchConfiguration, Command
from launch_ros.actions import Node
from launch_ros.descriptions import ParameterValue

def generate_launch_description():
    xacro_file = os.path.join(get_package_share_directory('exbot_description'), 'urdf', 'my_robot.urdf.xacro')
    use_sim_time = LaunchConfiguration('use_sim_time')
    use_joint_state_publisher = LaunchConfiguration('use_joint_state_publisher')
    declare_use_sim_time_arg = DeclareLaunchArgument(
        name='use_sim_time', default_value='false', description='Use simulation (Gazebo) clock if true'
    )
    declare_use_jsp_arg = DeclareLaunchArgument(
        name='use_joint_state_publisher',
        default_value='false',
        description='Fake joint states for RViz only; leave false with Gazebo',
    )
    robot_state_publisher_cmd = Node(
        package='robot_state_publisher', executable='robot_state_publisher', name='robot_state_publisher', output='screen',
        parameters=[{'robot_description': ParameterValue(Command(['xacro ', xacro_file]), value_type=str),
                     'use_sim_time': use_sim_time}]
    )
    joint_state_publisher_cmd = Node(
        package='joint_state_publisher',
        executable='joint_state_publisher',
        name='joint_state_publisher',
        output='screen',
        parameters=[{
            'robot_description': ParameterValue(Command(['xacro ', xacro_file]), value_type=str),
            'use_sim_time': use_sim_time,
        }],
        condition=IfCondition(use_joint_state_publisher),
    )
    ld = LaunchDescription()
    ld.add_action(declare_use_sim_time_arg)
    ld.add_action(declare_use_jsp_arg)
    ld.add_action(joint_state_publisher_cmd)
    ld.add_action(robot_state_publisher_cmd)
    return ld
