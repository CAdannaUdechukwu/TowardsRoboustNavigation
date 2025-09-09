import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch_ros.actions import Node

import launch_ros.actions
import launch_ros.descriptions


def generate_launch_description():
    return LaunchDescription([
        Node(
	    package='negative_obstacle_detection',
	    executable='negative_obstacle_detection',
	    parameters=[{'max_negative_height': -0.1},
	    {'base_frame': 'base_link'},
	    {'sensor_frame': 'camera_depth_optical_frame'}],
	)

    ])
