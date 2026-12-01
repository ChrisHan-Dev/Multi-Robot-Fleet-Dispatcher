import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch_ros.actions import Node

def generate_launch_description():
    pkg_gazebo = get_package_share_directory('warehouse_robot_gazebo')

    world_path = os.path.join(pkg_gazebo, 'worlds', 'warehouse.sdf')
    spawn_launch_path = os.path.join(pkg_gazebo, 'launch', 'spawn_robot.launch.py')

    # 1. Start Gazebo Sim Engine
    gz_sim = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(get_package_share_directory('ros_gz_sim'), 'launch', 'gz_sim.launch.py')
        ),
        launch_arguments={'gz_args': f'-r "{world_path}"'}.items()
    )

    # 2. Global Shared Bridge (/clock and /tf bridged ONCE to prevent TF_OLD_DATA)
    global_bridge = Node(
        package='ros_gz_bridge',
        executable='parameter_bridge',
        name='global_gz_bridge',
        arguments=[
            '/clock@rosgraph_msgs/msg/Clock[gz.msgs.Clock',
            '/tf@tf2_msgs/msg/TFMessage[gz.msgs.Pose_V'
        ],
        output='screen'
    )

    # 3. Spawn Robot 1 at (-2.5, 0.0) clear of central island_workstation
    spawn_robot_1 = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(spawn_launch_path),
        launch_arguments={
            'robot_name': 'robot_1',
            'x_pose': '-2.5',
            'y_pose': '0.0',
            'z_pose': '0.15'
        }.items()
    )

    # 3. Spawn Robot 2 at offset (2.5m along X, 2.0m along Y)
    spawn_robot_2 = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(spawn_launch_path),
        launch_arguments={
            'robot_name': 'robot_2',
            'x_pose': '2.5',
            'y_pose': '2.0',
            'z_pose': '0.15'
        }.items()
    )

    return LaunchDescription([
        gz_sim,
        global_bridge,
        spawn_robot_1,
        spawn_robot_2
    ])
