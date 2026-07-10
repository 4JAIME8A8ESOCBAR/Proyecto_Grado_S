from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from ament_index_python.packages import get_package_share_directory

import os


def generate_launch_description():

    pkg = get_package_share_directory(
        'robot_bringup'
    )

    return LaunchDescription([

        # Robot
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(
                os.path.join(
                    pkg,
                    'launch',
                    'robot.launch.py'
                )
            )
        ),

        # EKF
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(
                os.path.join(
                    pkg,
                    'launch',
                    'ekf.launch.py'
                )
            )
        ),

        # SLAM
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(
                os.path.join(
                    pkg,
                    'launch',
                    'slam.launch.py'
                )
            )
        ),

    ])