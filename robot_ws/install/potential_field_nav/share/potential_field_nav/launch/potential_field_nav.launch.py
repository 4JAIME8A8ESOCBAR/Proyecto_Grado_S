from launch import LaunchDescription
from launch_ros.actions import Node
import os
from ament_index_python.packages import get_package_share_directory


def generate_launch_description():
    pkg_share = get_package_share_directory('potential_field_nav')
    params = os.path.join(pkg_share, 'config', 'params.yaml')

        bringup_pkg = get_package_share_directory('robot_bringup')
    view_pkg = get_package_share_directory('view_robot_pkg')

    # URDF del robot (compartido en el paquete view_robot_pkg)
    urdf_file = os.path.join(view_pkg, 'urdf', 'robot_description.urdf')
    robot_description = Command('cat ' + urdf_file)

    # Parametros del SLAM asíncrono (slam_toolbox)
    slam_params = LaunchConfiguration('slam_params_file')
    use_sim_time = LaunchConfiguration('use_sim_time')
    start_lidar = LaunchConfiguration('start_lidar')
    serial_port = LaunchConfiguration('serial_port')

    declare_slam_params = DeclareLaunchArgument(
        'slam_params_file',
        default_value=os.path.join(bringup_pkg, 'config', 'mapper_params_online_async.yaml'),
        description='Archivo de parámetros para slam_toolbox (modo async)')

    declare_use_sim_time = DeclareLaunchArgument(
        'use_sim_time',
        default_value='false',
        description='Usar reloj de simulación')

    declare_start_lidar = DeclareLaunchArgument(
        'start_lidar',
        default_value='true',
        description='Iniciar nodo del RPLIDAR (false si ya está corriendo)')

    declare_serial_port = DeclareLaunchArgument(
        'serial_port',
        default_value='/dev/rplidar',
        description='Puerto serial del RPLIDAR (ej. /dev/ttyUSB0)')

    # 1. RPLIDAR A1: publica /scan
    lidar = Node(
        condition=IfCondition(start_lidar),
        package='sllidar_ros2',
        executable='sllidar_node',
        name='sllidar_node',
        parameters=[{
            'serial_port': serial_port,
            'serial_baudrate': 115200,
            'frame_id': 'laser_Link',
            'angle_compensate': True,
        }],
        output='screen')

    # 2. Robot State Publisher: publica TF del URDF
    rsp = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        name='robot_state_publisher',
        parameters=[{'robot_description': robot_description,
                     'use_sim_time': use_sim_time}],
        output='screen')

    return LaunchDescription([
        Node(
            package='potential_field_nav',
            executable='potential_field_navigator',
            name='potential_field_navigator',
            output='screen',
            parameters=[params],
            remappings=[
                ('/scan', '/scan'),
                ('/odom', '/odom'),
                ('/cmd_vel', '/cmd_vel'),
                ('/nn/spatial_detections', '/nn/spatial_detections'),
            ],
        ),
    ])
