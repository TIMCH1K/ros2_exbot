import os

from ament_index_python.packages import get_package_share_directory

from launch import LaunchDescription
from launch.substitutions import LaunchConfiguration
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch_ros.actions import Node
from nav2_common.launch import ReplaceString

def generate_launch_description():

	name = LaunchConfiguration('name')
	namespace = LaunchConfiguration('namespace')
	arb_type = LaunchConfiguration('arb_type')
	use_sim_time = LaunchConfiguration('use_sim_time')
	x_pos = LaunchConfiguration('x_pos')
	y_pos = LaunchConfiguration('y_pos')
	Y_orient = LaunchConfiguration('Y_orient')

	declare_use_sim_time_arg = DeclareLaunchArgument(
		name='use_sim_time',
		default_value='true',
		description='Use simulation (Gazebo) clock if true'
	)

	declare_x_pos_arg = DeclareLaunchArgument(
		name='x_pos',
		default_value='0.0',
		description='Robot position (x)'
	)

	declare_y_pos_arg = DeclareLaunchArgument(
		name='y_pos',
		default_value='0.0',
		description='Robot position (y)'
	)

	declare_Y_orient_arg = DeclareLaunchArgument(
		name='Y_orient',
		default_value='0.0',
		description='Robot orientation (yaw)'
	)

	robot_description_cmd = IncludeLaunchDescription(
		PythonLaunchDescriptionSource(
			[os.path.join(get_package_share_directory('exbot_description'), 'launch', 'description.launch.py')]),
		launch_arguments={'use_sim_time': use_sim_time}.items()
	)

	robot_controllers_cmd = IncludeLaunchDescription(
		PythonLaunchDescriptionSource(
			[os.path.join(get_package_share_directory('exbot_control'), 'launch', 'controllers.launch.py')]),
		launch_arguments={'use_sim_time': use_sim_time}.items()
	)

	spawn_entity_cmd = Node(
		package='ros_gz_sim',
		executable='create',
		name='urdf_spawner',
		output='screen',
		arguments=['-topic', ['/robot_description'],
				   '-x', x_pos,
				   '-y', y_pos,
				   '-Y', Y_orient]
	)

	gazebo_ros_bridge_cmd = Node(
		package='ros_gz_bridge',
		executable='parameter_bridge',
		name='robot_ros_gz_bridge',
		output='screen',
		parameters=[{'config_file': os.path.join(get_package_share_directory('exbot_gazebo'), 'config', 'bridge.yaml')}]
	)

	ld = LaunchDescription()

	ld.add_action(declare_use_sim_time_arg)
	ld.add_action(declare_x_pos_arg)
	ld.add_action(declare_y_pos_arg)
	ld.add_action(declare_Y_orient_arg)

	ld.add_action(robot_description_cmd)
	ld.add_action(robot_controllers_cmd)
	ld.add_action(spawn_entity_cmd)
	ld.add_action(gazebo_ros_bridge_cmd)

	return ld
