# ROS 2 Commands Reference - Multi-Robot Fleet Dispatcher

Tổng hợp các lệnh thường dùng để build, chạy mô phỏng, điều khiển robot (Teleop) và theo dõi dữ liệu cảm biến / Odometry.

---

## 1. Build Workspace
```bash
cd ~/Documents/multi-robot-fleet-dispatcher
source /opt/ros/humble/setup.bash
colcon build --symlink-install
```

*(Nếu gặp lỗi đường dẫn cũ sau khi đổi tên thư mục, xóa cache và build lại):*
```bash
rm -rf build install log
source /opt/ros/humble/setup.bash
colcon build --symlink-install
```

---

## 2. Khởi chạy Mô phỏng (Gazebo Fortress)

### Chạy hệ thống Multi-Robot (2 xe)
```bash
cd ~/Documents/multi-robot-fleet-dispatcher
source /opt/ros/humble/setup.bash
source install/setup.bash
ros2 launch warehouse_robot_gazebo multi_robot.launch.py
```

### Xem mô hình URDF trên RViz2 (không cần Gazebo)
```bash
source /opt/ros/humble/setup.bash
source install/setup.bash
ros2 launch warehouse_robot_description view_robot.launch.py
```

---

## 3. Điều khiển Robot (Teleop)

### Lái bằng bàn phím (`teleop_twist_keyboard`)
* **Điều khiển `robot_1`:**
  ```bash
    source /opt/ros/humble/setup.bash
    ros2 run teleop_twist_keyboard teleop_twist_keyboard --ros-args -r /cmd_vel:=/robot_1/cmd_vel
  ```
* **Điều khiển `robot_2`:**
  ```bash
  source /opt/ros/humble/setup.bash
  ros2 run teleop_twist_keyboard teleop_twist_keyboard --ros-args -r /cmd_vel:=/robot_2/cmd_vel
  ```

### Gửi lệnh vận tốc trực tiếp bằng CLI (`ros2 topic pub`)
* **Cho `robot_1` chạy thẳng ($v_x = 0.5\text{ m/s}$):**
  ```bash
  ros2 topic pub --once /robot_1/cmd_vel geometry_msgs/msg/Twist "{linear: {x: 0.5, y: 0.0, z: 0.0}, angular: {x: 0.0, y: 0.0, z: 0.0}}"
  ```
* **Cho `robot_1` quay tại chỗ ($\omega_z = 0.5\text{ rad/s}$):**
  ```bash
  ros2 topic pub --once /robot_1/cmd_vel geometry_msgs/msg/Twist "{linear: {x: 0.0, y: 0.0, z: 0.0}, angular: {x: 0.0, y: 0.0, z: 0.5}}"
  ```
* **Dừng khẩn cấp `robot_1`:**
  ```bash
  ros2 topic pub --once /robot_1/cmd_vel geometry_msgs/msg/Twist "{linear: {x: 0.0, y: 0.0, z: 0.0}, angular: {x: 0.0, y: 0.0, z: 0.0}}"
  ```

---

## 4. Theo dõi Odometry & Kiểm tra hệ thống (Debug)

### Hiển thị Odometry (Vị trí & Vận tốc thực tế)
* **Xem toàn bộ Odometry của `robot_1`:**
  ```bash
  ros2 topic echo /robot_1/odom
  ```
* **Xem Odometry của `robot_2`:**
  ```bash
  ros2 topic echo /robot_2/odom
  ```
* **Chỉ xem nhanh tọa độ vị trí (Position) hoặc vận tốc (Twist):**
  ```bash
  ros2 topic echo /robot_1/odom --field pose.pose.position
  ros2 topic echo /robot_1/odom --field twist.twist
  ```

### Kiểm tra danh sách Topic, Node & Tần số
```bash
# Liệt kê tất cả các topic đang hoạt động
ros2 topic list

# Kiểm tra tần số (Hz) cập nhật của Odometry
ros2 topic hz /robot_1/odom

# Xem trạng thái các khớp bánh xe (Joint States)
ros2 topic echo /robot_1/joint_states

# Kiểm tra dữ liệu Lidar 2D (/scan)
ros2 topic hz /robot_1/scan
ros2 topic echo /robot_1/scan --once
```

---

## 5. Trực quan hóa Dữ liệu Cảm biến (RViz2 & Cameras)

### Xem chùm tia quét Lidar 2D trên RViz2:
```bash
cd ~/Documents/multi-robot-fleet-dispatcher
source /opt/ros/humble/setup.bash
source install/setup.bash
rviz2 -d $(ros2 pkg prefix warehouse_robot_description)/share/warehouse_robot_description/rviz/fleet_monitor.rviz
```

### Xem hình ảnh trực tiếp từ Camera (RGB):
```bash
source /opt/ros/humble/setup.bash
ros2 run rqt_image_view rqt_image_view
```
*(Trên menu thả xuống, chọn topic `/robot_1/camera_front/image_raw` hoặc `/robot_1/camera_rear/image_raw`)*

---

## 6. Tự hành Đa Robot (AMCL + Nav2)

### Khởi chạy hệ thống Nav2 cho cả 2 robot (sau khi đã bật `multi_robot.launch.py`):
```bash
cd ~/Documents/multi-robot-fleet-dispatcher
source /opt/ros/humble/setup.bash
source install/setup.bash
ros2 launch warehouse_robot_gazebo multi_robot_nav2.launch.py
```

### Giao điểm đích (Goal Pose) tự động tránh vật cản:
* **Điều hướng `robot_1` tới $(2.0,\ -2.0)$:**
  ```bash
  source /opt/ros/humble/setup.bash
  ros2 action send_goal /robot_1/navigate_to_pose nav2_msgs/action/NavigateToPose "{pose: {header: {frame_id: 'map'}, pose: {position: {x: 2.0, y: -2.0, z: 0.0}, orientation: {w: 1.0}}}}"
  ```
* **Điều hướng `robot_2` tới $(-3.0,\ 2.5)$:**
  ```bash
  source /opt/ros/humble/setup.bash
  ros2 action send_goal /robot_2/navigate_to_pose nav2_msgs/action/NavigateToPose "{pose: {header: {frame_id: 'map'}, pose: {position: {x: -3.0, y: 2.5, z: 0.0}, orientation: {w: 1.0}}}}"
  ```
