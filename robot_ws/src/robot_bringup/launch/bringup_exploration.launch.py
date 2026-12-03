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


    slam = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(
                pkg,
                'launch',
                'slam.launch.py'
            )
        )
    )


    nav2 = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(
                pkg,
                'launch',
                'nav2_exploration.launch.py'
            )
        )
    )


    explore = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(
                pkg,
                'launch',
                'explore.launch.py'
            )
        )
    )


    return LaunchDescription([


        robot,


        TimerAction(
            period=5.0,
            actions=[
                ekf
            ]
        ),


        TimerAction(
            period=8.0,
            actions=[
                slam
            ]
        ),


        TimerAction(
            period=15.0,
            actions=[
                nav2
            ]
        ),


        TimerAction(
            period=20.0,
            actions=[
                explore
            ]
        )

    ])