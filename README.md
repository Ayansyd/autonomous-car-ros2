# 🚗 Autonomous Car Control — ROS2

A public MVP of a larger private project. This system converts a large-scale robot vehicle into an autonomous platform using ROS2, SLAM, sensor fusion, and a dual-compute architecture across Nvidia Jetson Orin and NXP S32G.

> Full production system is maintained in a private repository.

---

## System Architecture
```
┌─────────────────────────────────────────────────────────────────┐
│                        VEHICLE HARDWARE                         │
│                                                                 │
│  ┌──────────────────────┐      ┌──────────────────────────────┐ │
│  │   Nvidia Jetson Orin │      │      NXP S32G Board          │ │
│  │                      │      │   (Multi-core + M-cores)     │ │
│  │  • ROS2 stack        │      │   • Motor control            │ │
│  │  • SLAM / Nav2       │◄────►│   • Low-level actuation      │ │
│  │  • YOLOv5 detection  │      │   • Real-time safety         │ │
│  │  • Sensor fusion     │      │                              │ │
│  └──────────────────────┘      └──────────────────────────────┘ │
│           Ethernet (Zenoh protocol bridge)                       │
└─────────────────────────────────────────────────────────────────┘

Sensors attached to Jetson Orin:
  ├── YDLidar       → 2D laser scan  (/scan topic)
  ├── Intel RealSense → RGB-D camera (/camera topic)
  ├── IMU           → orientation + angular velocity
  ├── GPS           → global positioning
  └── Accelerometer → motion detection
```

---

## Software Architecture
```
┌─────────────────────────────────────────────────────────────────┐
│                      ROS2 NODE GRAPH                            │
│                                                                 │
│  YDLidar Driver                                                 │
│  /scan ──────────────────────────────────────────────────────►  │
│                                                                 │
│  IMU + Odom                                                     │
│  /odom ──────────────────────────────────────┐                  │
│  /imu  ───────────────────────────────────►  │                  │
│                                             ▼                  │
│                                    ┌─────────────────┐         │
│                                    │  SLAM Toolbox   │         │
│                                    │  (online async) │         │
│                                    └────────┬────────┘         │
│                                             │ /map             │
│                                             ▼                  │
│                                    ┌─────────────────┐         │
│                                    │   Nav2 Stack    │         │
│                                    │  • AMCL         │         │
│                                    │  • Planner      │         │
│                                    │  • Controller   │         │
│                                    └────────┬────────┘         │
│                                             │ /cmd_vel         │
│                                             ▼                  │
│                                    ┌─────────────────┐         │
│                                    │  Zenoh Bridge   │         │
│                                    │  ROS2 ↔ Zenoh   │         │
│                                    └────────┬────────┘         │
│                                             │ Ethernet         │
│                                             ▼                  │
│                                    ┌─────────────────┐         │
│                                    │   NXP S32G      │         │
│                                    │  Motor Control  │         │
│                                    └─────────────────┘         │
│                                                                 │
│  RealSense Camera                                               │
│  /camera ────────────────► YOLOv5 Detection ──► /detections    │
│                                                                 │
│  Android App ──► WebSocket ──► IAST Server ──► /cmd_vel        │
└─────────────────────────────────────────────────────────────────┘
```

---

## Communication Architecture
```
┌──────────────┐         ┌──────────────────┐        ┌──────────────┐
│ Android App  │         │  Jetson Orin     │        │  NXP S32G    │
│              │         │                  │        │              │
│  Manual      │─WebSkt─►│  IAST WS Server  │        │  Motor       │
│  Control     │         │  iast_server.py  │        │  Controllers │
│              │         │                  │        │              │
└──────────────┘         │  ROS2 Nav2 Stack │        │              │
                         │       │          │        │              │
                         │       ▼          │        │              │
                         │  Zenoh Bridge   ├─Eth───►│  Zenoh       │
                         │  /cmd_vel ──►   │        │  Subscriber  │
                         │  zenoh publish  │        │  → PWM/Motor │
                         └──────────────────┘        └──────────────┘

Network config:
  Jetson Orin  eth0:  192.168.1.10
  Jetson Orin  wlan0: 192.168.1.20
  NXP S32G:          192.168.1.100
```

---

## Repo Structure
```
autonomous_car_control/
├── run_robot.sh                        # Master startup script
├── real_bot_lidar_cmd_lidarabove/      # Main ROS2 workspace (Jetson)
│   └── src/
│       ├── jetson_pkg/                 # Core Jetson package
│       │   ├── launch/
│       │   │   ├── nav2.launch.py      # Full Nav2 autonomous launch
│       │   │   ├── slam_mapping.launch.py
│       │   │   └── online_async_launch.py
│       │   ├── config/
│       │   │   ├── nav2_params.yaml
│       │   │   ├── mapper_params_online_async.yaml
│       │   │   └── *.pgm / *.yaml      # Saved maps
│       │   └── jetson_pkg/
│       │       ├── odom_publisher.py   # Odometry from cmd_vel
│       │       └── cmd_to_odom.py
│       ├── ydlidar_ros2_driver/        # YDLidar ROS2 driver
│       └── YDLidar-SDK/               # YDLidar C++ SDK
│
├── ros_zenoh/                          # ROS2 ↔ Zenoh bridge
│   └── src/ros2_zenoh_bridge/
│       ├── ros2_zenoh_bridge.py        # Main bridge node
│       └── zenoh_eth.py               # Ethernet Zenoh config
│
├── IAST_mobile_controller/             # Android WebSocket controller
│   └── IAST_mobile_controller/iast_ws/
│       └── iast_server.py             # WebSocket server → /cmd_vel
│
├── Ign_issac_ros-master_full_launch/   # Simulation workspace (Ignition Gazebo)
│   └── src/
│       ├── new_four_diff_drive_description/  # Full robot URDF + sim
│       │   ├── urdf/                   # Robot description (xacro)
│       │   ├── launch/                 # Sim + Nav2 launch files
│       │   ├── config/                 # Nav2, EKF, SLAM configs
│       │   └── models/worlds/          # Gazebo world files
│       └── follow_waypoints/           # Waypoint following package
│
└── yolov5/                             # Object detection
    ├── cam_detection.py               # RealSense camera detection
    ├── ACC.py                         # Adaptive cruise control
    └── models/                        # YOLOv5 model definitions
```

---

## Quickstart

### Prerequisites
- ROS2 Humble
- Nvidia Jetson Orin with JetPack
- YDLidar connected on `/dev/ttyUSB0`
- Zenoh installed on both Jetson and S32G

### Build
```bash
# LiDAR + Nav2 workspace
cd real_bot_lidar_cmd_lidarabove
colcon build
source install/setup.bash

# Zenoh bridge
cd ../ros_zenoh
colcon build
source install/setup.bash
```

### Run (full system)
```bash
./run_robot.sh
```

This launches in separate terminals:
1. ROS2 Zenoh bridge (Jetson ↔ S32G over Ethernet)
2. IAST WebSocket server (Android app control)
3. Nav2 autonomous navigation + LiDAR

### SLAM Mapping (build a new map)
```bash
cd real_bot_lidar_cmd_lidarabove
source install/setup.bash
ros2 launch jetson_pkg slam_mapping.launch.py
```

### Autonomous Navigation (use saved map)
```bash
ros2 launch jetson_pkg nav2.launch.py
```

---

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Compute (AI/ROS) | Nvidia Jetson Orin |
| Compute (Motor) | NXP S32G (multi-core + M-cores) |
| Middleware | ROS2 Humble |
| SLAM | SLAM Toolbox (online async) |
| Navigation | Nav2 |
| Object Detection | YOLOv5 + Intel RealSense |
| Inter-board comms | Zenoh over Ethernet |
| Mobile control | WebSocket (Android → ROS2) |
| Simulation | Ignition Gazebo |
| Sensors | YDLidar, Intel RealSense, IMU, GPS, Accelerometer |

---

## Status

✅ SLAM mapping — working  
✅ Autonomous navigation (Nav2) — working  
✅ YDLidar ROS2 driver — working  
✅ Zenoh bridge (Jetson ↔ S32G) — working  
✅ Android WebSocket controller — working  
✅ YOLOv5 object detection — working  
🔄 Full system integration — in progress  

---

## Team

**Mohammed Ayan Syed and TEAM** — IAST Software Solutions

---

*This is a public MVP. The full production system including motor control firmware, sensor calibration, and fleet management is maintained privately.*
