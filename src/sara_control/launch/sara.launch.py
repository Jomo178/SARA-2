import os

from ament_index_python import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription
from launch.conditions import IfCondition
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue
from launch_xml.launch_description_sources import XMLLaunchDescriptionSource


def generate_launch_description():
    slam_on = LaunchConfiguration('slam_on')
    foxglove_on = LaunchConfiguration('foxglove_on')
    use_sim_time = LaunchConfiguration('use_sim_time')

    slam_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(
                get_package_share_directory('slam_toolbox'),
                'launch',
                'online_async_launch.py',
            )
        ),
        launch_arguments={
            'slam_params_file': '/sara_ws/config/slam.yaml',
            'use_sim_time': use_sim_time,
        }.items(),
        condition=IfCondition(slam_on),
    )

    foxglove_launch = IncludeLaunchDescription(
        XMLLaunchDescriptionSource(
            os.path.join(
                get_package_share_directory('foxglove_bridge'),
                'launch',
                'foxglove_bridge_launch.xml',
            )
        ),
        condition=IfCondition(foxglove_on),
    )

    return LaunchDescription([
        DeclareLaunchArgument('slam_on', default_value='false', description='Enable SLAM Toolbox'),
        DeclareLaunchArgument('foxglove_on', default_value='true', description='Enable Foxglove Bridge'),
        DeclareLaunchArgument(
            'use_sim_time',
            default_value='false',
            description='Use simulation time from the ROS /clock topic',
        ),
        tf2_node,
        slam_launch,
        foxglove_launch,
    ])
