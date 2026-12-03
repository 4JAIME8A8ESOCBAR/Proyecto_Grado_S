import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch_ros.actions import ComposableNodeContainer, Node
from launch_ros.descriptions import ComposableNode

def generate_launch_description():
    pkg_dir = get_package_share_directory('detect_people')
    config_path = os.path.join(pkg_dir, 'config', 'params.yaml')

    container = ComposableNodeContainer(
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
                    config_path,
                    {
                        # Forzado de parámetros de inferencia directo en el contenedor de Jazzy
                        'nn.i_enable_nn': True,
                        'nn.i_model_name': 'mobilenet-ssd',
                        'nn.i_spatial_calc_img_fx': 0
                    }
                ]
            )
        ],
        output='screen',
    )

    nodo_detector = Node(
        package='detect_people',
        executable='detector_rescate',
        name='detector_rescate_node',
        output='screen',
        parameters=[{'use_sim_time': False}]
    )

    return LaunchDescription([
        container,
        nodo_detector
    ])