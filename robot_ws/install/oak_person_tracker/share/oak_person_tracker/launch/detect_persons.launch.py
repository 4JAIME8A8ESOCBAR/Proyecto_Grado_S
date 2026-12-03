import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch_ros.actions import Node, ComposableNodeContainer
from launch_ros.descriptions import ComposableNode

def generate_launch_description():
    pkg_dir = get_package_share_directory('oak_person_tracker')
    params_file = os.path.join(pkg_dir, 'config', 'person_detection.yaml')

    # Contenedor composable instanciado directamente con el YAML de tu paquete
    oak_container = ComposableNodeContainer(
        name='oak_container',
        namespace='',
        package='rclcpp_components',
        executable='component_container',
        composable_node_descriptions=[
            ComposableNode(
                package='depthai_ros_driver_v3',
                plugin='depthai_ros_driver::Driver',
                name='oak',
                parameters=[
                    params_file,
                    {
                        'camera.i_pipeline_type': 'SpatialDetection',
                        'nn.i_nn_config_path': 'depthai_ros_driver_v3/person_detection',
                        'nn.i_enable': True
                    }
                ]
            )
        ],
        output='screen',
    )

    # 2. TF estático: Posición de la OAK-D respecto al robot (base_link)
    oak_static_tf = Node(
        package='tf2_ros',
        executable='static_transform_publisher',
        name='oak_static_tf',
        arguments=['--x', '0.15', '--y', '0.0', '--z', '0.25', 
                   '--yaw', '0', '--pitch', '0', '--roll', '0', 
                   '--frame-id', 'base_link', '--child-frame-id', 'oak']
    )

    return LaunchDescription([
        oak_static_tf,
        oak_container
    ])