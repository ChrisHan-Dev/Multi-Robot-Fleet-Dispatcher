# PROJECT STATUS & HANDOVER REPORT: MULTI-ROBOT FLEET DISPATCHER
*Generated for seamless context restoration in the next session.*

---

## 1. Project Overview & Environment
- **Project Name:** Multi-Robot Fleet Dispatcher
- **Target OS:** Ubuntu 22.04 LTS (x86_64)
- **ROS 2 Version:** ROS 2 Humble
- **Gazebo Simulator:** Gazebo Fortress (Ignition Gazebo 6.18.0)
- **Workspace Target Directory:** `~/Documents/multi-robot-fleet-dispatcher` (renamed from `Multi-Robot Fleet Dispatcher` to eliminate spaces)
- **Mentor Rules:** Strictly governed by `rules.md` (Physical intuition first, Data flow diagram before code, Incremental build, AI explains 100% - User writes 10% TODO, High vs Low Fidelity awareness).

---

## 2. Completed Milestones & Current Architecture

### A. Package 1: `warehouse_robot_description`
- **Chassis Geometry (Aligned with REP-103):**
  - Chassis: $1.2\text{ m}$ along $+X$ (Forward / Heading), $0.8\text{ m}$ along $Y$ (Width), $0.1\text{ m}$ along $Z$ (Height). Mass: $80\text{ kg}$.
  - 4 continuous drive wheels mounted on chassis sides:
    - Wheel radius: $0.1\text{ m}$
    - Wheel separation (Track width): $0.9\text{ m}$ ($y = \pm 0.45\text{ m}$)
    - Wheelbase: $0.9\text{ m}$ ($x = \pm 0.45\text{ m}$)
    - Rotation axis: $Y$ axis (`xyz="0 1 0"`), driving robot along $+X$.
  - Heading Marker: Orange marker at front bumper ($X = 0.61\text{ m}$).
- **Sensors:**
  - `camera_front`: Mounted at front bumper ($X = 0.61\text{ m}$), optical frame rotated per REP-103.
  - `camera_rear`: Mounted at rear bumper ($X = -0.61\text{ m}$, yaw = $\pi$).
  - `lift.xacro` & Tines: Temporarily commented out in `warehouse_robot.urdf.xacro` to verify baseline mobile base navigation first.
- **Gazebo Dynamic Plugins (`gz_plugins.xacro`):**
  - Parameterized by `$(arg robot_name)`:
    - `DiffDrive`: listens to `$(arg robot_name)/cmd_vel`, drives 4 continuous joints, publishes odom to `$(arg robot_name)/odom`, and broadcasts `tf` (`$(arg robot_name)/odom` $\rightarrow$ `$(arg robot_name)/base_footprint`).
    - `OdometryPublisher`: 50 Hz dead-reckoning odometry.
    - `JointStatePublisher`: Publishes 4 wheel continuous joint states to `$(arg robot_name)/joint_states`.

### B. Package 2: `warehouse_robot_gazebo`
- **SDF Worlds (`worlds/empty_warehouse.sdf`):**
  - Empty ground plane with `gz-sim-physics-system`, `gz-sim-scene-broadcaster-system`, and `gz-sim-sensors-system` (OGRE2 engine for rendering cameras).
- **Spawn Module (`launch/spawn_robot.launch.py`):**
  - Fully dynamic launch file accepting: `robot_name`, `x_pose`, `y_pose`, `z_pose`.
  - Compiles Xacro with dynamic command: `robot_description = Command(['xacro "', xacro_file, '" robot_name:=', robot_name])`.
  - Spawns robot into Gazebo and encapsulates `robot_state_publisher` under `namespace=robot_name` with `frame_prefix=[robot_name, '/']`.
  - Runs dedicated `ros_gz_bridge` for each robot (`cmd_vel`, `odom`, `camera_front`, `camera_rear`, `joint_states`, `tf`).
- **Fleet Launch (`launch/multi_robot.launch.py`):**
  - Launches Gazebo Fortress with `empty_warehouse.sdf`.
  - Spawns `robot_1` at $(0.0, 0.0, 0.15)$.
  - Spawns `robot_2` at $(2.5, 2.0, 0.15)$.

---

## 3. Current Status & Exact Step We Are In

We have completed:
- **[DONE] Step 1:** Single robot mobile base dynamic driving, odometry echo, camera bridge and RViz2 visualization (`RobotModel` and image feeds verified).
- **[DONE] Step 2: Multi-Robot Namespace & Independent Control:**
  - Files `spawn_robot.launch.py` and `multi_robot.launch.py` written and verified.
  - Fix applied: Wrapped Xacro file path in quotes in `spawn_robot.launch.py` to prevent bash space-splitting errors.
  - Fix applied: Wrapped `robot_description` with `ParameterValue(robot_description, value_type=str)` in `spawn_robot.launch.py` to prevent ROS 2 Humble YAML parser exception on raw XML URDF.
  - Fully tested: 2 robots spawned in Gazebo Fortress at $(0, 0)$ and $(2.5, 2.0)$, verified independent topic isolation (`/robot_1/cmd_vel`, `/robot_2/cmd_vel`, `/robot_1/odom`, `/robot_2/odom`), and verified independent teleop / programmatic velocity driving.

- **[DONE] Step 3: Warehouse Environment & Layout:**
  - Created `worlds/warehouse.sdf` ($20\text{ m} \times 16\text{ m}$ perimeter walls, 4 symmetric storage racks, and central `island_workstation`).
  - Updated `multi_robot.launch.py` to load `warehouse.sdf` and spawn `robot_1` at $(-2.5, 0.0, 0.15)$ and `robot_2` at $(2.5, 2.0, 0.15)$.
- **[DONE] Step 4:** Lidar & SLAM / Nav2 multi-robot navigation:
  - **[DONE] Step 4.1:** Integrated 360-deg 2D GPU Lidar (`lidar_macro.xacro`) and bridged `/scan` for both robots.
  - **[DONE] Step 4.2:** Configured `slam_toolbox`, mapped `warehouse.sdf`, and saved `maps/warehouse_map.{yaml,pgm}` (aligned origin `[-10.02, -8.01, 0]` to Gazebo world frame and cleared dynamic `robot_2` silhouette).
  - **[DONE] Step 4.3:** Configured shared `map_server` + independent namespaced `amcl` & `nav2` stacks (`nav2_params.yaml`, `multi_robot_nav2.launch.py`), added global `/clock` and single `/tf` bridge in `multi_robot.launch.py`, and added safety lower shelf to `island_workstation` ($Z = 0.24\text{ m}$). End-to-end simultaneous navigation verified (`robot_1` and `robot_2` both `SUCCEEDED`).
- **[UPCOMING] Step 5:** Multi-Robot Fleet Dispatcher Node (Task Queue, Intersection / Traffic Control, and Automated Pick-and-Drop Dispatching).

---

## 4. Quick-Start Guide for Next Session

After renaming the workspace folder and opening it in IDE:

1. Clean old build artifacts (containing old folder paths):
   ```bash
   cd ~/Documents/multi-robot-fleet-dispatcher
   rm -rf build install log
   source /opt/ros/humble/setup.bash
   colcon build
   ```

2. Test 2-Robot Fleet Launch:
   ```bash
   source /opt/ros/humble/setup.bash
   source install/setup.bash
   ros2 launch warehouse_robot_gazebo multi_robot.launch.py
   ```

3. Test Driving:
   - Drive Robot 1: `ros2 run teleop_twist_keyboard teleop_twist_keyboard --ros-args -r /cmd_vel:=/robot_1/cmd_vel`
   - Drive Robot 2: `ros2 run teleop_twist_keyboard teleop_twist_keyboard --ros-args -r /cmd_vel:=/robot_2/cmd_vel`
