from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription, TimerAction
from launch.launch_description_sources import PythonLaunchDescriptionSource

from ament_index_python.packages import get_package_share_directory

import os


def generate_launch_description():

    pkg = get_package_share_directory(
        'robot_bringup'
    )


    map_p = IncludeLaunchDescription(
            PythonLaunchDescriptionSource(
                os.path.join(
                    pkg, 
                    'launch', 
                    'bringup_mapping.launch.py'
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


        # Robot + sensores
        #robot,


        # Esperar TF y odom
        TimerAction(
            period=5.0,
            actions=[
                map_p
            ]
        ),


        # Nav2 después
        TimerAction(
            period=12.0,
            actions=[
                nav2
            ]
        )


    ])