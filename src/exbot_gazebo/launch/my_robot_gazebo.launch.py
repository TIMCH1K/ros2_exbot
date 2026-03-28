import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.substitutions import LaunchConfiguration
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource

def generate_launch_description():
    world = LaunchConfiguration('world')
    use_sim_time = LaunchConfiguration('use_sim_time')
    x_pos = LaunchConfiguration('x_pos')
    y_pos = LaunchConfiguration('y_pos')
    Y_orient = LaunchConfiguration('Y_orient')

    declare_world_arg = DeclareLaunchArgument(
        name='world', default_value=os.path.join(get_package_share_directory('exbot_gazebo'), 'worlds', 'empty_world.world'),
        description='Specify world file'
    )
    declare_use_sim_time_arg = DeclareLaunchArgument(name='use_sim_time', default_value='true', description='Use simulation clock')
    declare_x_pos_arg = DeclareLaunchArgument(name='x_pos', default_value='0.0', description='Robot position (x)')
    declare_y_pos_arg = DeclareLaunchArgument(name='y_pos', default_value='0.0', description='Robot position (y)')
    declare_Y_orient_arg = DeclareLaunchArgument(name='Y_orient', default_value='0.0', description='Robot orientation (yaw)')

    gazebo_cmd = IncludeLaunchDescription(
        PythonLaunchDescriptionSource([os.path.join(get_package_share_directory('exbot_gazebo'), 'launch', 'gazebo.launch.py')]),
        launch_arguments={'world': world}.items()
    )
    spawn_robot_cmd = IncludeLaunchDescription(
        PythonLaunchDescriptionSource([os.path.join(get_package_share_directory('exbot_gazebo'), 'launch', 'my_robot_spawn.launch.py')]),
        launch_arguments={'use_sim_time': use_sim_time, 'x_pos': x_pos, 'y_pos': y_pos, 'Y_orient': Y_orient}.items()
    )
    ld = LaunchDescription()
    ld.add_action(declare_world_arg)
    ld.add_action(declare_use_sim_time_arg)
    ld.add_action(declare_x_pos_arg)
    ld.add_action(declare_y_pos_arg)
    ld.add_action(declare_Y_orient_arg)
    ld.add_action(gazebo_cmd)
    ld.add_action(spawn_robot_cmd)
    return ld
