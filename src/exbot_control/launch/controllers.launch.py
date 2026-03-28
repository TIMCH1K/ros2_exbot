from launch import LaunchDescription
from launch.substitutions import LaunchConfiguration
from launch.actions import DeclareLaunchArgument, RegisterEventHandler
from launch_ros.actions import Node
from launch.event_handlers import OnProcessExit

def generate_launch_description():

	use_sim_time = LaunchConfiguration('use_sim_time')

	declare_use_sim_time_arg = DeclareLaunchArgument(
		name='use_sim_time',
		default_value='false',
		description='Use simulation (Gazebo) clock if true'
	)

	joint_state_broadcaster_spawner_cmd = Node(
		package="controller_manager",
		executable="spawner",
		name='joint_state_broadcaster',
		arguments=['joint_state_broadcaster',
			 	   '--controller-manager-timeout', '20'],
		parameters=[{'use_sim_time': use_sim_time}]
	)

	arm_controller_spawner_cmd = Node(
		package="controller_manager",
		executable="spawner",
		name='robot_controller',
		arguments=['ex_controller'],
		parameters=[{'use_sim_time': use_sim_time}]
	)

	delayed_arm_controller_spawner_cmd = RegisterEventHandler(
		event_handler=OnProcessExit(
			target_action=joint_state_broadcaster_spawner_cmd,
			on_exit=[arm_controller_spawner_cmd]
		)
	)

	ld = LaunchDescription()

	ld.add_action(declare_use_sim_time_arg)

	ld.add_action(joint_state_broadcaster_spawner_cmd)
	ld.add_action(delayed_arm_controller_spawner_cmd)

	return ld
