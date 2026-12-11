from setuptools import find_packages, setup
from glob import glob
import os
package_name = 'fire_distance_tracker'

setup(
    name=package_name,
    version='0.0.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        (
            'share/ament_index/resource_index/packages',
            ['resource/'+ package_name]
        ),
        (
            'share/' + package_name,
            ['package.xml']
        ),
        (
            os.path.join('share', package_name, 'launch'),
            glob('launch/*.launch.py')
        ),
        (
            os.path.join('share', package_name, 'config'),
            glob('config/*.yaml')
        )
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='mka',
    maintainer_email='meenakshika0918@gmail.com',
    description='Fire detection and depth-based distance estimation using Orbbec camera',
    license='TODO: License declaration',
    extras_require={
        'test': [
            'pytest',
        ],
    },
    entry_points={
        'console_scripts': [
               'fire_detection = fire_distance_tracker.fire_detection_node:main',
        ],
    },
)
