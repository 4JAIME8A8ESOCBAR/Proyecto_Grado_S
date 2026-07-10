from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration
from ament_index_python.packages import get_package_share_directory

from launch_ros.actions import Node

from nav2_common.launch import RewrittenYaml

import os


def generate_launch_description():

    lifecycle_nodes=[
        'map_server',
        'amcl',
        'controller_server',
        'planner_server',
        'behavior_server',
        'bt_navigator',
        'velocity_smoother'
    ]

    pkg = os.path.dirname(os.path.dirname(__file__))


    params_file = os.path.join(pkg,'config','nav2_params.yaml')


    use_sim_time = LaunchConfiguration('use_sim_time')


    autostart = LaunchConfiguration('autostart')

    use_respawn = LaunchConfiguration('use_respawn')

    log_level = LaunchConfiguration('log_level')

    remappings = [
        ('/tf','tf'),
        ('/tf_static','tf_static')
    ]


    configured_params = RewrittenYaml(
        source_file=params_file,
        root_key='',
        param_rewrites={
            'use_sim_time': use_sim_time,
            'autostart': autostart
        },
        convert_types=True
    )

    map_file = LaunchConfiguration('map')


    return LaunchDescription([


        DeclareLaunchArgument(
            'use_sim_time',
            default_value='false'
        ),


        DeclareLaunchArgument(
            'autostart',
            default_value='true'
        ),
        
        DeclareLaunchArgument(
            'use_respawn',
            default_value='false'
        ),

        DeclareLaunchArgument(
            'log_level',
            default_value='info'
        ),

        DeclareLaunchArgument(
            'map',
            default_value=os.path.join(
                get_package_share_directory('robot_bringup'),
                'maps',
                'mapa.yaml'
            ),
            description='Mapa a cargar'
        ),

        # ======================
        # MAP_SERVER
        # ======================
        Node(
            package='nav2_map_server',
            executable='map_server',
            name='map_server',
            output='screen',
            parameters=[
                configured_params,
                {
                    'yaml_filename': map_file
                }
            ]
        ),

        # ======================
        # AMCL
        # ======================
        Node(
            package='nav2_amcl',
            executable='amcl',
            name='amcl',
            output='screen',
            parameters=[
                configured_params,
                {
                    'use_sim_time': False,
                    'base_frame_id':'base_footprint',
                    'odom_frame_id':'odom',
                    'global_frame_id':'map',
                    'scan_topic':'/scan'
                }
            ]
        ),

        # =================
        # nav2_velocity_smoother
        # =================
        Node(
            package='nav2_velocity_smoother',
            executable='velocity_smoother',
            name='velocity_smoother',
            output='screen',
            parameters=[configured_params],
            remappings=[
                ('cmd_vel','cmd_vel_nav'),
                ('cmd_vel_smoothed','cmd_vel')
            ]
        ),

        # =========================
        # CONTROLLER
        # =========================

        Node(
            package='nav2_controller',
            executable='controller_server',
            output='screen',
            respawn=use_respawn,
            respawn_delay=2.0,
            parameters=[configured_params],
            arguments=['--ros-args', '--log-level', log_level],
            remappings=remappings + [
                ('/tf','tf'), 
                ('/tf_static','tf_static'),
                ('cmd_vel', 'cmd_vel_nav')
                ]
        ),


        # =========================
        # PLANNER
        # =========================

        Node(
            package='nav2_planner',
            executable='planner_server',
            name='planner_server',
            output='screen',
            respawn=use_respawn,
            respawn_delay=2.0,
            parameters=[configured_params],
            arguments=['--ros-args', '--log-level', log_level],
            remappings=remappings
        ),
        

        # =========================
        # BEHAVIOR
        # =========================

        Node(
            package='nav2_behaviors',
            executable='behavior_server',
            name='behavior_server',
            output='screen',
            respawn=use_respawn,
            respawn_delay=2.0,
            parameters=[configured_params],
            arguments=['--ros-args', '--log-level', log_level],
            remappings=remappings + [('cmd_vel', 'cmd_vel_nav')],
        ),



        # =========================
        # BT NAVIGATOR
        # =========================

        Node(
            package='nav2_bt_navigator',
            executable='bt_navigator',
            name='bt_navigator',
            output='screen',
            respawn=use_respawn,
            respawn_delay=2.0,
            parameters=[configured_params],
            arguments=['--ros-args', '--log-level', log_level],
            remappings=remappings,
        ),



        # =========================
        # LIFECYCLE
        # =========================

        Node(
            package='nav2_lifecycle_manager',
            executable='lifecycle_manager',
            name='lifecycle_manager_navigation',
            output='screen',
            arguments=['--ros-args', '--log-level', log_level],
            parameters=[{'autostart': autostart}, {'node_names': lifecycle_nodes}],
        )


    ])