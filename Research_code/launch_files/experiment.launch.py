import os

import ament_index_python.packages
from ament_index_python.packages import get_package_share_directory
import launch
import launch_ros.actions
from launch.actions import IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource


import yaml


def generate_launch_description():
    # There are two different ways to pass parameters to a non-composed node;
    # either by specifying the path to the file containing the parameters, or by
    # passing a dictionary containing the key -> value pairs of the parameters.
    # When starting a *composed* node on the other hand, only the dictionary
    # style is supported.  To keep the code between the non-composed and
    # composed launch file similar, we use that style here as well.
    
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
        IncludeLaunchDescription( 
              PythonLaunchDescriptionSource([get_package_share_directory('nav2_bringup') ,  
                        '/launch/navigation_launch.py']),
            launch_arguments={'params_file': params_file,'use_sim_time': 'true'}.items()
            ),
        IncludeLaunchDescription( 
              PythonLaunchDescriptionSource([get_package_share_directory('slam_toolbox') ,  
                        '/launch/online_async_launch.py']),
            launch_arguments={'use_sim_time': 'true'}.items()
            ),
        
        
        ]
    )
