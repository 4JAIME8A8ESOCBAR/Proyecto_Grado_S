from launch import LaunchDescription
from launch_ros.actions import LifecycleNode
from launch.actions import EmitEvent
from launch_ros.events.lifecycle import ChangeState
from lifecycle_msgs.msg import Transition

from ament_index_python.packages import get_package_share_directory

import os


def generate_launch_description():

    pkg = get_package_share_directory(
        'robot_bringup'
    )

    slam_config = os.path.join(
        pkg,
        'config',
        'mapper_params_online_async.yaml'
    )


    slam_node = LifecycleNode(

        package='slam_toolbox',
        executable='async_slam_toolbox_node',
        name='slam_toolbox',
        namespace='',   
        output='screen',
        parameters=[
            slam_config
        ]
    )


    return LaunchDescription([

        slam_node,

        # CONFIGURE
        EmitEvent(
            event=ChangeState(
                lifecycle_node_matcher=lambda action:
                    action == slam_node,

                transition_id=
                    Transition.TRANSITION_CONFIGURE
            )
        ),

        # ACTIVATE
        EmitEvent(
            event=ChangeState(
                lifecycle_node_matcher=lambda action:
                    action == slam_node,

                transition_id=
                    Transition.TRANSITION_ACTIVATE
            )
        )

    ])