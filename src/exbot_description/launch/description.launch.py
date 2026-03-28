import os

from ament_index_python.packages import get_package_share_directory

from launch import LaunchDescription
from launch.substitutions import LaunchConfiguration, Command
from launch.actions import DeclareLaunchArgument
from launch_ros.actions import Node
from launch_ros.descriptions import ParameterValue

def generate_launch_description():

	xacro_file = os.path.join(get_package_share_directory('exbot_description'), 'urdf', 'my_robot.urdf.xacro')

	use_sim_time = LaunchConfiguration('use_sim_time')

	declare_use_sim_time_arg = DeclareLaunchArgument(
		name='use_sim_time',
		default_value='false',
		description='Use simulation (Gazebo) clock if true'
	)

	robot_state_publisher_cmd = Node(
		package='robot_state_publisher',
		executable='robot_state_publisher',
		name='robot_state_publisher',
		output='screen',
		parameters=[{'robot_description': ParameterValue(Command(['xacro ', xacro_file]), value_type=str)},
					{'use_sim_time': use_sim_time}]
	)

	ld = LaunchDescription()

	ld.add_action(declare_use_sim_time_arg)

	ld.add_action(robot_state_publisher_cmd)

	return ld
