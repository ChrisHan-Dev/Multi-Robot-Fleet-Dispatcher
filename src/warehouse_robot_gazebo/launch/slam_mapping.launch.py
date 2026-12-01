import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch_ros.actions import Node

def generate_launch_description():
    pkg_gazebo = get_package_share_directory('warehouse_robot_gazebo')
    slam_params_file = os.path.join(pkg_gazebo, 'config', 'mapper_params_online_async.yaml')

    start_async_slam_toolbox_node = Node(
        package='slam_toolbox',
        executable='async_slam_toolbox_node',
        name='slam_toolbox',
        output='screen',
        parameters=[
            slam_params_file,
            {'use_sim_time': True}
        ]
    )

    return LaunchDescription([
        start_async_slam_toolbox_node
    ])
