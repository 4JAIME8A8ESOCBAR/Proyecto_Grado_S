import os
from glob import glob
from setuptools import find_packages, setup

package_name = 'oak_person_tracker'

setup(
    name=package_name,
    version='0.0.1',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
	# Incluir archivos de la carpeta launch
        (os.path.join('share', package_name, 'launch'), glob('launch/*.launch.py')),
        (os.path.join('share', package_name, 'config'), glob('config/*.yaml')),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='raspandres',
    maintainer_email='jaime.escobar.c@ucb.edu.bo',
    description='TODO: Detección de personas 3D con cámara OAK-D en ROS 2',
    license='TODO: Apache-2.0 License declaration',
    extras_require={
        'test': [
            'pytest',
        ],
    },
    entry_points={
        'console_scripts': [
		'person_detector = oak_person_tracker.person_detector_node:main',
        ],
    },
)
