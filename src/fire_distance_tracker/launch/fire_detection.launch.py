
from launch import LaunchDescription
from launch_ros.actions import Node
from ament_index_python.packages import get_package_share_directory
import os


def generate_launch_description():

    package_dir = get_package_share_directory(
        "fire_distance_tracker"
    )

    config_file = os.path.join(
        package_dir, "config", "fire_detection.yaml"
    )

    return LaunchDescription([
        Node(
            package="fire_distance_tracker",
            executable="fire_detection",
            name="fire_detection_node",
            output="screen",
            parameters=[config_file]
        )
    ])

