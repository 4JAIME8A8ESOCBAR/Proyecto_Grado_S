from launch import LaunchDescription
from launch_ros.actions import Node
from ament_index_python.packages import get_package_share_directory
from launch.substitutions import Command
from launch_ros.parameter_descriptions import ParameterValue

import os


def generate_launch_description():

    pkg_path = get_package_share_directory('scanbot_description')

    urdf_file = os.path.join(
        pkg_path,
        'urdf',
        'scanbot_description.urdf.xacro'
    )

    rviz_config = os.path.join(
        pkg_path,
        'rviz',
        'scanbot.rviz'
    )

    robot_desc = ParameterValue(
    Command(['xacro ', urdf_file]),
    value_type=str)

    return LaunchDescription([

        Node(
            package='robot_state_publisher',
            executable='robot_state_publisher',
            output='screen',
            parameters=[{
                'robot_description': robot_desc
            }]
        ),
        
        Node(
            package='joint_state_publisher_gui',
            executable='joint_state_publisher_gui',
            output='screen'
        ),

        Node(
            package='rviz2',
            executable='rviz2',
            arguments=['-d', rviz_config],
            output='screen'
        )

    ])