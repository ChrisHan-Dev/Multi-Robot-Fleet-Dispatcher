import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import Command, LaunchConfiguration
from launch_ros.actions import Node

def generate_launch_description():
    pkg_share = get_package_share_directory('warehouse_robot_description')
    default_xacro_path = os.path.join(pkg_share, 'urdf', 'warehouse_robot.urdf.xacro')
    default_rviz_config = os.path.join(pkg_share, 'rviz', 'warehouse_robot.rviz')

    use_sim_time = LaunchConfiguration('use_sim_time', default='false')

    # Convert Xacro to URDF via Command substitution
    robot_description = Command(['xacro ', default_xacro_path])

    return LaunchDescription([
        DeclareLaunchArgument(
            'use_sim_time',
            default_value='false',
            description='Use simulation (Gazebo) clock if true'
        ),

        # Publishes standard TF tree from URDF
        Node(
            package='robot_state_publisher',
            executable='robot_state_publisher',
            name='robot_state_publisher',
            output='screen',
            parameters=[{
                'robot_description': robot_description,
                'use_sim_time': use_sim_time
            }]
        ),

        # GUI slider to inspect joints (lift_joint, tine_extend_joint, wheels)
        Node(
            package='joint_state_publisher_gui',
            executable='joint_state_publisher_gui',
            name='joint_state_publisher_gui',
            output='screen'
        ),

        # RViz2 visualizer
        Node(
            package='rviz2',
            executable='rviz2',
            name='rviz2',
            output='screen',
            arguments=['-d', default_rviz_config] if os.path.exists(default_rviz_config) else []
        )
    ])

