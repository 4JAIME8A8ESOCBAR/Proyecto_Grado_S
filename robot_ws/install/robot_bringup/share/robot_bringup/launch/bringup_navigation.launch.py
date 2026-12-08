from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription, TimerAction
from launch.launch_description_sources import PythonLaunchDescriptionSource
from ament_index_python.packages import get_package_share_directory

import os


def generate_launch_description():

    pkg = get_package_share_directory(
        'robot_bringup'
    )


    robot = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(
                pkg,
                'launch',
                'robot.launch.py'
            )
        )
    )


    ekf = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(
                pkg,
                'launch',
                'ekf.launch.py'
            )
        )
    )


    nav2 = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(
                pkg,
                'launch',
                'nav2.launch.py'
            )
        )
    )


    return LaunchDescription([


        # Robot base
        robot,


        # Esperar sensores y TF
        TimerAction(
            period=5.0,
            actions=[
                ekf
            ]
        ),


        # Levantar Nav2
        TimerAction(
            period=12.0,
            actions=[
                nav2
            ]
        )

    ])