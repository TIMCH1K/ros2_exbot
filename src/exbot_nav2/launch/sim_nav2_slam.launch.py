import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription, SetEnvironmentVariable, TimerAction
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration


def generate_launch_description():
    use_sim_time = LaunchConfiguration("use_sim_time")
    params_file = LaunchConfiguration("params_file")

    declare_use_sim_time = DeclareLaunchArgument(
        "use_sim_time", default_value="true", description="Use simulation clock"
    )

    exbot_share = get_package_share_directory("exbot_nav2")
    default_params_file = os.path.join(exbot_share, "config", "nav2_params.yaml")
    fastdds_profile_file = os.path.join(exbot_share, "config", "fastdds_profile.xml")
    declare_params_file = DeclareLaunchArgument(
        "params_file", default_value=default_params_file, description="Nav2 params file"
    )

    gazebo_bringup = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(
                get_package_share_directory("exbot_gazebo"),
                "launch",
                "my_robot_gazebo.launch.py",
            )
        ),
        launch_arguments={"use_sim_time": use_sim_time}.items(),
    )

    nav2_bringup = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(
                get_package_share_directory("nav2_bringup"), "launch", "bringup_launch.py"
            )
        ),
        launch_arguments={
            "use_sim_time": use_sim_time,
            "slam": "True",
            "use_localization": "True",
            "autostart": "true",
            "params_file": params_file,
        }.items(),
    )

    delayed_nav2_bringup = TimerAction(
        period=14.0,
        actions=[nav2_bringup],
    )

    disable_fastdds_shm = SetEnvironmentVariable(
        name="FASTDDS_BUILTIN_TRANSPORTS",
        value="UDPv4",
    )
    fastdds_profile = SetEnvironmentVariable(
        name="FASTRTPS_DEFAULT_PROFILES_FILE",
        value=fastdds_profile_file,
    )

    return LaunchDescription(
        [
            fastdds_profile,
            disable_fastdds_shm,
            declare_use_sim_time,
            declare_params_file,
            gazebo_bringup,
            delayed_nav2_bringup,
        ]
    )

