import os

import ament_index_python.packages
from ament_index_python.packages import get_package_share_directory
import launch
import launch_ros.actions
from launch.actions import IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource


import yaml


def generate_launch_description():
    share_dir = ament_index_python.packages.get_package_share_directory('kobuki_node')
    # There are two different ways to pass parameters to a non-composed node;
    # either by specifying the path to the file containing the parameters, or by
    # passing a dictionary containing the key -> value pairs of the parameters.
    # When starting a *composed* node on the other hand, only the dictionary
    # style is supported.  To keep the code between the non-composed and
    # composed launch file similar, we use that style here as well.
    params_file = os.path.join(share_dir, 'config', 'kobuki_node_params.yaml')
    with open(params_file, 'r') as f:
        params = yaml.safe_load(f)['kobuki_ros_node']['ros__parameters']
    kobuki_ros_node = launch_ros.actions.Node(package='kobuki_node',
                                              executable='kobuki_ros_node',
                                              output='both',
                                              parameters=[params])

    share_dir = ament_index_python.packages.get_package_share_directory('kobuki_velocity_smoother')

    # There are two different ways to pass parameters to a non-composed node;
    # either by specifying the path to the file containing the parameters, or by
    # passing a dictionary containing the key -> value pairs of the parameters.
    # When starting a *composed* node on the other hand, only the dictionary
    # style is supported.  To keep the code between the non-composed and
    # composed launch file similar, we use that style here as well.
    params_file = os.path.join(share_dir, 'config', 'velocity_smoother_params.yaml')
    with open(params_file, 'r') as f:
        params = yaml.safe_load(f)['kobuki_velocity_smoother']['ros__parameters']
    velocity_smoother_node = launch_ros.actions.Node(
        package='kobuki_velocity_smoother',
        executable='velocity_smoother',
        name='velocity_smoother',
        output='both',
        parameters=[params],
        remappings=[
            ('~/smoothed', '/commands/velocity'),
            ('~/input', '/cmd_vel'),
            ],
        )

    scan_filter_node = launch_ros.actions.Node(
        package='laser_scan_filter',
        executable='scan_filter',
        name='scan_filter',
        output='both',
        remappings=[
            ('/scan_filter/filtered_scan', '/scan'),
            ],
        )
    
    share_dir = ament_index_python.packages.get_package_share_directory('kobuki_bumper2pc')
    bumper_params = os.path.join(share_dir,'config','kobuki_bumper2pc_params.yaml')
    bumper_node = launch_ros.actions.Node(
        package='kobuki_bumper2pc',
        executable='kobuki_bumper2pc_node',
        output='both',
        parameters=[bumper_params],
        remappings=[
            ('/core_sensors', '/sensors/core'),
            ],
        )
    
    share_dir = ament_index_python.packages.get_package_share_directory('turtlebot_launch')
    params_file = os.path.join(share_dir, 'nav2_params.yaml')

    
    """
    with open(params_file, 'r') as f:
        params = yaml.safe_load(f)
    nav2_bringup_node = Node(
        package='nav2_bringup',
        executable='bringup',
        name='nav2_bringup',
        output='both',
        parameters=[params]
    )
    """


    return launch.LaunchDescription([
        kobuki_ros_node, 
        velocity_smoother_node,
        scan_filter_node,
        bumper_node,
        IncludeLaunchDescription(
              PythonLaunchDescriptionSource([get_package_share_directory('turtlebot_launch') ,
                        '/turtlebot_description.launch.py'])
              ),
        IncludeLaunchDescription(
              PythonLaunchDescriptionSource([get_package_share_directory('turtlebot_launch') ,
                        '/kinect_min.launch.py']),
            ),
        IncludeLaunchDescription( 
              PythonLaunchDescriptionSource([get_package_share_directory('turtlebot_launch') ,  
                        '/rplidar_a1_launch.py'])
            ),
        IncludeLaunchDescription( 
              PythonLaunchDescriptionSource([get_package_share_directory('nav2_bringup') ,  
                        '/launch/navigation_launch.py']),
            launch_arguments={'params_file': params_file}.items()
            ),
        IncludeLaunchDescription( 
              PythonLaunchDescriptionSource([get_package_share_directory('slam_toolbox') ,  
                        '/launch/online_async_launch.py'])
            ),
        IncludeLaunchDescription( 
              PythonLaunchDescriptionSource([get_package_share_directory('negative_obstacle_detection') ,  
                        '/negative_obstacle.launch.py'])
            ),
        IncludeLaunchDescription( 
              PythonLaunchDescriptionSource([get_package_share_directory('ultrasonic') ,  
                        '/ultrasonic.launch.py'])
            ),
        
        
        ]
    )
