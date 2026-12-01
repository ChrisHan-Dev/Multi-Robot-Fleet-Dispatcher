import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import GroupAction, TimerAction
from launch_ros.actions import Node, PushRosNamespace
from nav2_common.launch import ReplaceString, RewrittenYaml


def create_robot_nav2_stack(robot_name, init_x, init_y, params_template):
    """Create a namespaced Nav2 + AMCL stack for a single robot."""
    substituted_params = ReplaceString(
        source_file=params_template,
        replacements={
            '<ROBOT_NAME>': robot_name,
            '<INIT_X>': str(init_x),
            '<INIT_Y>': str(init_y),
        }
    )

    configured_params = RewrittenYaml(
        source_file=substituted_params,
        param_rewrites={},
        root_key=robot_name,
        convert_types=True,
    )

    lifecycle_nodes = [
        'amcl',
        'controller_server',
        'planner_server',
        'behavior_server',
        'bt_navigator',
        'waypoint_follower',
    ]

    quiet_args = ['--ros-args', '--log-level', 'warn']

    return GroupAction([
        PushRosNamespace(robot_name),

        Node(
            package='nav2_amcl',
            executable='amcl',
            name='amcl',
            output='screen',
            arguments=quiet_args,
            parameters=[configured_params],
        ),
        Node(
            package='nav2_controller',
            executable='controller_server',
            name='controller_server',
            output='screen',
            arguments=quiet_args,
            parameters=[configured_params],
        ),
        Node(
            package='nav2_planner',
            executable='planner_server',
            name='planner_server',
            output='screen',
            arguments=quiet_args,
            parameters=[configured_params],
        ),
        Node(
            package='nav2_behaviors',
            executable='behavior_server',
            name='behavior_server',
            output='screen',
            arguments=quiet_args,
            parameters=[configured_params],
        ),
        Node(
            package='nav2_bt_navigator',
            executable='bt_navigator',
            name='bt_navigator',
            output='screen',
            arguments=quiet_args,
            parameters=[configured_params],
        ),
        Node(
            package='nav2_waypoint_follower',
            executable='waypoint_follower',
            name='waypoint_follower',
            output='screen',
            arguments=quiet_args,
            parameters=[configured_params],
        ),
        Node(
            package='nav2_lifecycle_manager',
            executable='lifecycle_manager',
            name='lifecycle_manager_navigation',
            output='screen',
            parameters=[
                {'use_sim_time': True},
                {'autostart': True},
                {'node_names': lifecycle_nodes},
            ],
        ),
    ])


def generate_launch_description():
    pkg_gazebo = get_package_share_directory('warehouse_robot_gazebo')
    map_yaml_file = os.path.join(pkg_gazebo, 'maps', 'warehouse_map.yaml')
    params_template = os.path.join(pkg_gazebo, 'config', 'nav2_params.yaml')

    # 1. Shared Map Server at root namespace (/map)
    map_server = Node(
        package='nav2_map_server',
        executable='map_server',
        name='map_server',
        output='screen',
        arguments=['--ros-args', '--log-level', 'warn'],
        parameters=[
            {'use_sim_time': True},
            {'yaml_filename': map_yaml_file},
        ],
    )

    map_lifecycle = Node(
        package='nav2_lifecycle_manager',
        executable='lifecycle_manager',
        name='lifecycle_manager_map',
        output='screen',
        parameters=[
            {'use_sim_time': True},
            {'autostart': True},
            {'node_names': ['map_server']},
        ],
    )

    # 2. Independent Nav2 Stacks for robot_1 and robot_2 (staggered to avoid DDS startup contention)
    nav2_robot_1 = TimerAction(
        period=1.0,
        actions=[create_robot_nav2_stack('robot_1', -2.5, 0.0, params_template)]
    )
    nav2_robot_2 = TimerAction(
        period=5.0,
        actions=[create_robot_nav2_stack('robot_2', 2.5, 2.0, params_template)]
    )

    return LaunchDescription([
        map_server,
        map_lifecycle,
        nav2_robot_1,
        nav2_robot_2,
    ])
