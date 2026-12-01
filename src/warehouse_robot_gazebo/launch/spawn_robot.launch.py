import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import Command, LaunchConfiguration
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue

def generate_launch_description():
    pkg_desc = get_package_share_directory('warehouse_robot_description')

    # Input launch arguments
    robot_name = LaunchConfiguration('robot_name')
    x_pose = LaunchConfiguration('x_pose')
    y_pose = LaunchConfiguration('y_pose')
    z_pose = LaunchConfiguration('z_pose')

    # 1. Process Xacro with dynamic robot_name argument
    # Wrap xacro_file in quotes to handle directory names with spaces
    xacro_file = os.path.join(pkg_desc, 'urdf', 'warehouse_robot.urdf.xacro')
    robot_description = Command(['xacro "', xacro_file, '" robot_name:=', robot_name])

    # 2. Robot State Publisher in dedicated robot namespace
    robot_state_publisher = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        output='screen',
        namespace=robot_name,
        parameters=[{
            'robot_description': ParameterValue(robot_description, value_type=str),
            'use_sim_time': True,
            'frame_prefix': [robot_name, '/']
        }]
    )

    # 3. Spawn Robot Entity into Gazebo Sim
    spawn_entity = Node(
        package='ros_gz_sim',
        executable='create',
        arguments=[
            '-string', robot_description,
            '-name', robot_name,
            '-x', x_pose,
            '-y', y_pose,
            '-z', z_pose
        ],
        output='screen'
    )

    # 4. Parameter bridge dedicated for this robot
    gz_bridge = Node(
        package='ros_gz_bridge',
        executable='parameter_bridge',
        arguments=[
            # cmd_vel: ROS 2 -> Gazebo
            [robot_name, '/cmd_vel@geometry_msgs/msg/Twist]gz.msgs.Twist'],
            # odom: Gazebo -> ROS 2
            [robot_name, '/odom@nav_msgs/msg/Odometry[gz.msgs.Odometry'],
            # camera_front: Gazebo -> ROS 2
            [robot_name, '/camera_front/image_raw@sensor_msgs/msg/Image[gz.msgs.Image'],
            [robot_name, '/camera_front/camera_info@sensor_msgs/msg/CameraInfo[gz.msgs.CameraInfo'],
            # camera_rear: Gazebo -> ROS 2
            [robot_name, '/camera_rear/image_raw@sensor_msgs/msg/Image[gz.msgs.Image'],
            [robot_name, '/camera_rear/camera_info@sensor_msgs/msg/CameraInfo[gz.msgs.CameraInfo'],
            # 2D Lidar scan: Gazebo -> ROS 2
            [robot_name, '/scan@sensor_msgs/msg/LaserScan[gz.msgs.LaserScan'],
            # joint_states
            ['/', robot_name, '/joint_states@sensor_msgs/msg/JointState[gz.msgs.Model']
        ],
        output='screen'
    )

    return LaunchDescription([
        DeclareLaunchArgument('robot_name', default_value='robot_1'),
        DeclareLaunchArgument('x_pose', default_value='0.0'),
        DeclareLaunchArgument('y_pose', default_value='0.0'),
        DeclareLaunchArgument('z_pose', default_value='0.15'),
        robot_state_publisher,
        spawn_entity,
        gz_bridge
    ])