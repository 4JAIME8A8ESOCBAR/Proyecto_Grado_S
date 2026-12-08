from launch import LaunchDescription
from launch_ros.actions import Node

from ament_index_python.packages import get_package_share_directory

from launch.substitutions import Command
from launch_ros.parameter_descriptions import ParameterValue

import os



def generate_launch_description():


    # ==========================
    # URDF / XACRO
    # ==========================

    pkg_description = get_package_share_directory(
        'scanbot_description'
    )


    xacro_file = os.path.join(
        pkg_description,
        'urdf',
        'scanbot_description.urdf.xacro'
    )


    robot_description = ParameterValue(
        Command([
            'xacro ',
            xacro_file
        ]),
        value_type=str
    )


    return LaunchDescription([


        # ==========================
        # ROBOT STATE PUBLISHER
        # ==========================

        Node(
            package='robot_state_publisher',
            executable='robot_state_publisher',
            name='robot_state_publisher',
            output='screen',
            parameters=[
                {
                    'robot_description': robot_description
                }
            ]
        ),



        # ==========================
        # LIDAR
        # ==========================

        Node(
            package='sllidar_ros2',
            executable='sllidar_node',
            name='sllidar_node',
            output='screen',
            parameters=[
                {
                    'serial_port':'/dev/ttyUSB0',
                    'serial_baudrate':115200,
                    'frame_id':'laser_link',
                    'angle_compensate':True
                }
            ]
        )


    ])