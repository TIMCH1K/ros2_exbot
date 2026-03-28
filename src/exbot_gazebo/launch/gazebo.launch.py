import os

from ament_index_python.packages import get_package_share_directory

from launch import LaunchDescription
from launch.substitutions import LaunchConfiguration
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch_ros.actions import Node

def generate_launch_description():
	
	world = LaunchConfiguration('world')

	declare_world_arg = DeclareLaunchArgument(
		name='world',
		default_value=os.path.join(get_package_share_directory('exbot_gazebo'), 'worlds', 'empty_world.world'),
		description='Specify world file'
	)

	gzserver_cmd = IncludeLaunchDescription(
		PythonLaunchDescriptionSource(
			[os.path.join(get_package_share_directory('ros_gz_sim'), 'launch', 'gz_sim.launch.py')]),
		launch_arguments={'gz_args': ['-r -s -v4 ', world],
						  'on_exit_shutdown': 'true'}.items()
	)

	gzclient_cmd = IncludeLaunchDescription(
		PythonLaunchDescriptionSource(
			[os.path.join(get_package_share_directory('ros_gz_sim'), 'launch', 'gz_sim.launch.py')]),
		launch_arguments={'gz_args': '-g -v4 '}.items()
	)

	gazebo_ros_bridge_cmd = Node(
		package='ros_gz_bridge',
		executable='parameter_bridge',
		output='screen',
		parameters=[{'config_file': os.path.join(get_package_share_directory('exbot_gazebo'), 'config', 'gz_bridge.yaml')}]
	)

	ld = LaunchDescription()

	ld.add_action(declare_world_arg)

	ld.add_action(gzserver_cmd)
	ld.add_action(gzclient_cmd)
	ld.add_action(gazebo_ros_bridge_cmd)

	return ld
