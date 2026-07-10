import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch_ros.actions import Node

def generate_launch_description():
    # 1. Rutas de los paquetes y archivos
    depthai_ros_dist = get_package_share_directory('depthai_ros_driver_v3')
    pkg_dir = get_package_share_directory('detect_people')
    config_path = os.path.join(pkg_dir, 'config', 'params.yaml')
    
    # 2. Forzamos el archivo params.yaml pasándolo como argumento del launch oficial
    launch_camara_oficial = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(depthai_ros_dist, 'launch', 'driver.launch.py')
        ),
        launch_arguments={
            'params_file': config_path  # <--- ¡ESTO OBLIGA AL DRIVER A USAR TU CONFIGURACIÓN!
        }.items()
    )

    # 3. Lanzamos tu nodo de procesamiento en paralelo
    nodo_detector_tesis = Node(
        package='detect_people',
        executable='detector_rescate',
        name='detector_rescate_node',
        output='screen'
    )

    return LaunchDescription([
        launch_camara_oficial,
        nodo_detector_tesis
    ])