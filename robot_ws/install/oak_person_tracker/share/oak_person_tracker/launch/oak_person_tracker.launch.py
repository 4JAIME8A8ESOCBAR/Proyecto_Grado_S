from launch import LaunchDescription
from launch_ros.actions import Node

def generate_launch_description():
    return LaunchDescription([
        # Publicar TF estático para el marco de la cámara respecto a base_link
        Node(
            package='tf2_ros',
            executable='static_transform_publisher',
            name='oak_frame_broadcaster',
            arguments=['0.15', '0.0', '0.25', '0', '0', '0', 'base_link', 'oak_frame']
        ),
        # Nodo detector de personas
        Node(
            package='oak_person_tracker',
            executable='person_detector',
            name='spatial_person_detector',
            output='screen'
        )
    ])
