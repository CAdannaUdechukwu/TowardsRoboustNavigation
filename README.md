# 🐢 TurtleBot Navigation & Obstacle Detection

This repository contains a modular ROS2-based setup to enable a TurtleBot to navigate indoor environments while detecting both positive and negative obstacles using LiDAR, Kinect, ultrasonic, and bumper sensors. It includes custom parameter tuning, multi-sensor fusion, and metrics logging.

## 📦 Packages

* `turtlebot_launch`: Launches all core components and customized navigation parameters.
* `ultrasonic`: Publishes ultrasonic data as `PointCloud2` for integration into the costmap.
* `negative_obstacle_detection`: Detects drop-offs/holes by analyzing point clouds from the Kinect.
* `log_counter`: Collects navigation performance metrics like costmap resets, spin/backup behavior, and distance traveled.

---

## 1️⃣ `turtlebot_launch`

### 🔧 Custom Parameter Configs

* **`nav2_params.yaml`**:

  * **Local Costmap**:

    * `observation_sources`: `kinect bumper negative`
    * `obstacle_layer.observation_sources`: `scan ultrasonic`
  * **Global Costmap**:

    * `observation_sources`: `scan negative`

### 🚀 Launch Files

#### ✅ `research.launch.py`

Launches all navigation-related nodes:

**Nodes launched:**

* Kobuki base
* Velocity smoother
* Laser scan filter
* Kobuki bumper to pointcloud
* Kinect
* LiDAR
* Ultrasonic
* Negative obstacle detection
* Modified Nav2 stack

**Command:**

```bash
ros2 launch turtlebot_launch research.launch.py
```

#### 🗺️ `localization_launch.py`

Used to load a pre-recorded map.

**Command:**

```bash
ros2 launch turtlebot_launch localization_launch.py map:=/turtlebot_launch/maps/Floor2.yaml
```

*Alternative:*

```bash
ros2 launch nav2_bringup localization_launch.py
```

---

## 2️⃣ `ultrasonic`

### 🔌 Description

This package connects to the ultrasonic sensor and publishes readings as a `sensor_msgs/PointCloud2` topic used by the costmap.

### 📄 Files

* `ultrasonic/ultrasonic.py`: Sensor connection & publishing logic.
* `launch/ultrasonic.launch.py`: Included in the main launch file.

---

## 3️⃣ `negative_obstacle_detection`

### 🕳️ Description

Detects negative obstacles using Kinect depth data by filtering points below the ground plane and projecting them onto the costmap.

### 📄 Files

* `src/negative_obstacle_detection.cpp`: Filtering and projection logic.
* `launch/negative_obstacle.launch.py`: Included in `research.launch.py`.

---

## 4️⃣ `log_counter`

### 📊 Description

Tracks and logs key navigation events and metrics, such as:

* Number of global and local costmap resets
* Spin, backup, and wait behavior counts
* Total distance traveled
* Total time elapsed
* Average velocity

### 📄 Output Example

```
Received request to clear entirely the global_costmap: 9
Received request to clear entirely the local_costmap: 25
Running spin: 7
Running backup: 6
Running wait: 7
Final distance traveled: 504.28 meters
Elapsed time: 2198.12 seconds
Average Velocity: 0.23 m/s
```

This is useful for benchmarking different parameter setups or sensor configurations.

---

## 🛠️ Build Instructions

```bash
# Source ROS2 environment
source /opt/ros/humble/setup.bash

# Clone and build
cd ~/ros2_ws/src
git clone <this-repo-url>
cd ~/ros2_ws
colcon build
source install/setup.bash
```

---

## 🚀 Run Instructions

```bash
# Terminal 1: Main system
ros2 launch turtlebot_launch research.launch.py

# Terminal 2: Localization
ros2 launch turtlebot_launch localization_launch.py map:=/turtlebot_launch/maps/Floor2.yaml
```

---

## 🤝 Contributing

Pull requests are welcome! If you'd like to suggest improvements or new features, feel free to open an issue.

---

## 📄 License

MIT License – see `LICENSE` file.

