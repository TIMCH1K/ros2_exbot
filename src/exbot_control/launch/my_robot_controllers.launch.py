from launch import LaunchDescription
from launch.substitutions import LaunchConfiguration
from launch.actions import DeclareLaunchArgument, RegisterEventHandler
from launch_ros.actions import Node
from launch.event_handlers import OnProcessExit

def generate_launch_description():
    use_sim_time = LaunchConfiguration('use_sim_time')
    declare_use_sim_time_arg = DeclareLaunchArgument(
        name='use_sim_time', default_value='false', description='Use simulation (Gazebo) clock if true'
    )
    joint_state_broadcaster_spawner = Node(
        package="controller_manager", executable="spawner", name='joint_state_broadcaster',
        arguments=['joint_state_broadcaster', '--controller-manager-timeout', '20'],
        parameters=[{'use_sim_time': use_sim_time}]
    )
    ackermann_controller_spawner = Node(
        package="controller_manager", executable="spawner", name='ackermann_controller',
        arguments=[
            'ackermann_controller',
            '--controller-manager-timeout', '120',
        ],
        parameters=[{'use_sim_time': use_sim_time}]
    )
    arm_controller_spawner = Node(
        package="controller_manager", executable="spawner", name='arm_controller',
        arguments=['arm_controller'], parameters=[{'use_sim_time': use_sim_time}]
    )
    gripper_controller_spawner = Node(
        package="controller_manager", executable="spawner", name='gripper_controller',
        arguments=['gripper_controller'], parameters=[{'use_sim_time': use_sim_time}]
    )
    delayed_ackermann = RegisterEventHandler(
        event_handler=OnProcessExit(target_action=joint_state_broadcaster_spawner, on_exit=[ackermann_controller_spawner])
    )
    delayed_arm = RegisterEventHandler(
        event_handler=OnProcessExit(target_action=ackermann_controller_spawner, on_exit=[arm_controller_spawner])
    )
    delayed_gripper = RegisterEventHandler(
        event_handler=OnProcessExit(target_action=arm_controller_spawner, on_exit=[gripper_controller_spawner])
    )
    ld = LaunchDescription()
    ld.add_action(declare_use_sim_time_arg)
    ld.add_action(joint_state_broadcaster_spawner)
    ld.add_action(delayed_ackermann)
    ld.add_action(delayed_arm)
    ld.add_action(delayed_gripper)
    return ld
