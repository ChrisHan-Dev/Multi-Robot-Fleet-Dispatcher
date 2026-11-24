import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch_ros.actions import Node
import xacro

def generate_launch_description():
    pkg_gazebo = get_package_share_directory('warehouse_robot_gazebo')
    pkg_desc = get_package_share_directory('warehouse_robot_description')

    # 1. Path to empty warehouse SDF world
    world_path = os.path.join(pkg_gazebo, 'worlds', 'empty_warehouse.sdf')

    # 2. Process Xacro to generate URDF
    xacro_file = os.path.join(pkg_desc, 'urdf', 'warehouse_robot.urdf.xacro')
    robot_description_raw = xacro.process_file(xacro_file).toxml()

    # 3. Robot State Publisher Node
    robot_state_publisher = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        output='screen',
        parameters=[{'robot_description': robot_description_raw, 'use_sim_time': True}]
    )

    # 4. Launch Gazebo Fortress with empty world
    # Wrap world_path in quotes to protect against spaces in workspace directory path
    gz_sim = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(get_package_share_directory('ros_gz_sim'), 'launch', 'gz_sim.launch.py')
        ),
        launch_arguments={'gz_args': f'-r "{world_path}"'}.items()
    )

    # 5. Spawn Robot Entity into Gazebo Sim
    spawn_robot = Node(
        package='ros_gz_sim',
        executable='create',
        arguments=[
            '-string', robot_description_raw,
            '-name', 'robot_1',
            '-x', '0.0',
            '-y', '0.0',
            '-z', '0.15'
        ],
        output='screen'
    )

    # 6. ros_gz_bridge: Bi-directional topic bridge between ROS 2 and Gazebo Fortress
    # Syntax: '<topic_name>@<ros2_type>[<direction>]<gz_type>'
    #   ]: ROS 2 -> Gazebo Fortress
    #   [: Gazebo Fortress -> ROS 2
    gz_bridge = Node(
        package='ros_gz_bridge',
        executable='parameter_bridge',
        arguments=[
            # cmd_vel: ROS 2 Twist -> Gazebo Twist
            'robot_1/cmd_vel@geometry_msgs/msg/Twist]gz.msgs.Twist',
            # odom: Gazebo Odometry -> ROS 2 Odometry
            'robot_1/odom@nav_msgs/msg/Odometry[gz.msgs.Odometry',
            # tf: Gazebo Pose_V -> ROS 2 TFMessage
            '/tf@tf2_msgs/msg/TFMessage[gz.msgs.Pose_V',
            # joint_states: Gazebo Model -> ROS 2 JointState
            '/joint_states@sensor_msgs/msg/JointState[gz.msgs.Model',
            # Camera bridge (Gazebo -> ROS 2)
            'robot_1/camera_front/camera_info@sensor_msgs/msg/CameraInfo[gz.msgs.CameraInfo',
            'robot_1/camera_front/image_raw@sensor_msgs/msg/Image[gz.msgs.Image',
            'robot_1/camera_rear/camera_info@sensor_msgs/msg/CameraInfo[gz.msgs.CameraInfo',
            'robot_1/camera_rear/image_raw@sensor_msgs/msg/Image[gz.msgs.Image',
        ],
        output='screen'
    )

    return LaunchDescription([
        gz_sim,
        robot_state_publisher,
        spawn_robot,
        gz_bridge
    ])