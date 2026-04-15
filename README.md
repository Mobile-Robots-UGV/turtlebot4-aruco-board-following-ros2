# turtlebot4-aruco-board-following-ros2

ROS 2 Jazzy packages for real-time ArUco board detection, 6-DoF pose estimation, board tracking, and autonomous TurtleBot 4 following using the OAK-D camera.

---

## 1. Overview

This repository contains our hardware-integrated ROS 2 Jazzy implementation for detecting an ArUco marker board with the TurtleBot 4 OAK-D camera, estimating its 6-DoF pose in real time, publishing tracking-relevant ROS topics, and commanding the robot to follow the board while maintaining a desired stand-off distance and keeping it centered in the camera frame.

This work is part of the **SmartFollower & Tracker (SFT)** project, whose larger mission is to build an indoor TurtleBot 4–based autonomous system that can:

- detect and acquire an object of interest (OOI),
- track it robustly,
- follow it safely,
- recover from temporary target loss,
- and eventually generate mapping / reconstruction evidence for anomaly investigation.

Within that larger picture, this repository delivers the **perception-to-control board-following stack**:
- camera calibration,
- board geometry configuration,
- compressed image subscription from the TurtleBot 4 OAK-D,
- ArUco board detection,
- pose estimation,
- board visibility reporting,
- TF publication,
- and closed-loop following behavior on the real robot.

---

## 2. Relation to Milestone 2

This repository directly supports our **Milestone 2: SmartFollower & Tracker Mid-Point Technical Proof**.

Milestone 2 establishes that our system has progressed beyond basic board-pose estimation and into an integrated target-tracking and following pipeline on hardware. In that milestone, we describe the mid-point system as extending the baseline ArUco-board pose pipeline toward:

- real-time ArUco board detection and 6-DoF pose estimation,
- target tracking,
- closed-loop following control,
- recovery-aware behavior,
- RViz / TF integration,
- and deployment on TurtleBot 4 with the OAK-D over ROS 2 Jazzy.

This repository captures the part of that stack that we completed and validated in hardware:

### What is implemented here
- **camera calibration to metric pose estimation**
- **physical board geometry configuration**
- **hardware OAK-D camera integration**
- **ArUco board detection from the TurtleBot 4 RGB stream**
- **real-time board pose estimation in camera frame**
- **tracking-oriented ROS topic publication**
- **closed-loop robot following**
- **safe stop behavior when the board is absent**

### Why this matters for Milestone 2
Milestone 2 is about showing that the project is no longer just “seeing markers,” but is now using perception outputs to drive real robot behavior. This repository demonstrates exactly that transition:
- from **pose-only perception**
- to **perception + tracking + robot following**

In other words, this repo is one of the main technical bridges between the original ArUco board pose work and the broader SmartFollower & Tracker system.

---

## 3. Relation to the Bigger Picture of the Assignment Requirements

The SmartFollower & Tracker project scope includes:
- ArUco-based object detection and tracking,
- smart following control,
- safe recovery behavior,
- eventual obstacle interaction,
- and reconstruction / evidence generation.

This repository contributes to those requirements in the following way:

### 3.1 Object acquisition and tracking
The board detector estimates the target pose relative to the robot camera in real time. This provides the robot with direct geometric information about:
- where the board is laterally (`x`),
- how far away it is (`z`),
- and whether it is currently visible.

That gives the system a practical target-acquisition and tracking front end.

### 3.2 Smart following behavior
The follower node converts board pose into robot velocity commands:
- linear velocity regulates stand-off distance,
- angular velocity regulates horizontal centering,
- and the robot stops if the target disappears.

This satisfies the core “smart following” requirement in a minimal but functional way.

### 3.3 Hardware validation
This repository is not only simulation-side or offline processing. It was integrated and tested on:
- TurtleBot 4,
- OAK-D RGB camera pipeline,
- ROS 2 Jazzy,
- real topic interfaces,
- and real command publication to the robot base.

That hardware integration is important because the project requirements are framed around an operational robotic system, not just an algorithm in isolation.

### 3.4 Foundation for later milestones
The outputs from this repository are intended to feed the next layers of the project:
- state estimation,
- robust recovery,
- simulation integration,
- mapping / reconstruction,
- and broader navigation / obstacle-aware behaviors.

So this repo should be viewed as the **target perception and close-range following foundation** of the larger SFT architecture.

---

## 4. What This Repository Contains

This repository is organized into two ROS 2 Python packages.

```text
turtlebot4-aruco-board-following-ros2/
├── README.md
├── .gitignore
├── board_pose_ros/
│   ├── package.xml
│   ├── setup.py
│   ├── setup.cfg
│   ├── resource/
│   │   └── board_pose_ros
│   ├── launch/
│   │   └── board_pose.launch.py
│   ├── config/
│   │   ├── camera_calib_oak.npz
│   │   └── board_config.json
│   └── board_pose_ros/
│       ├── __init__.py
│       └── board_pose_node.py
└── board_follower_ros/
    ├── package.xml
    ├── setup.py
    ├── setup.cfg
    ├── resource/
    │   └── board_follower_ros
    ├── launch/
    │   └── board_follower.launch.py
    ├── config/
    │   └── board_follower.yaml
    └── board_follower_ros/
        ├── __init__.py
        └── board_follower_node.py
````

---

## 5. Package Descriptions

## 5.1 `board_pose_ros`

This package is the perception front end.

It subscribes to the TurtleBot 4 OAK-D compressed RGB image topic, detects the configured ArUco board, estimates the board pose using camera calibration and known board geometry, and publishes ROS topics that are useful for tracking, control, debugging, and visualization.

### Main responsibilities

* subscribe to compressed RGB images from the OAK-D
* decode frames for OpenCV processing
* detect the configured ArUco board
* estimate 6-DoF pose using `cv2.solvePnP`
* publish board pose
* publish board visibility status
* publish detected marker IDs
* publish roll / pitch / yaw if enabled
* broadcast TF from camera frame to board frame

### Typical outputs

* `/robot_09/board_pose`
* `/robot_09/board_visible`
* `/robot_09/board_used_ids`
* `/robot_09/board_rpy`
* `/tf`

### Why it matters

This package converts raw camera data into structured geometric target information that can be consumed by downstream control and planning modules.

---

## 5.2 `board_follower_ros`

This package is the closed-loop controller layer.

It subscribes to the board pose topic and publishes `TwistStamped` commands to the TurtleBot 4 base so that the robot:

* stays approximately a fixed distance from the board,
* keeps the board centered in the camera frame,
* and stops when the board is absent.

### Main responsibilities

* subscribe to board pose
* compute distance error from target stand-off distance
* compute lateral centering error from board `x`
* generate linear and angular velocity commands
* clamp commands to safe maximum values
* stop when board detections time out

### Control idea

* `z` controls forward/backward motion
* `x` controls rotation
* no board detection for a short timeout means stop

### Why it matters

This is the step that turns perception into actual robot behavior.

---

## 6. What We Completed

This repository reflects a full implementation chain from sensing to actuation:

### 6.1 Camera calibration

We calibrated the camera and saved the intrinsics / distortion parameters in a reusable calibration file.

### 6.2 Board geometry definition

We defined the physical marker board layout in metric coordinates so that pose estimation is based on known real-world geometry rather than pixel heuristics.

### 6.3 Hardware camera integration

We integrated with the TurtleBot 4 OAK-D image pipeline and handled the ROS topic interface required for compressed image transport.

### 6.4 Real-time board detection

We implemented ArUco-based board detection on the TurtleBot 4 camera stream.

### 6.5 Pose estimation

We estimated the target board pose in camera frame using the detected marker correspondences and the calibrated camera model.

### 6.6 Topic publication and TF

We published ROS-native outputs for downstream integration:

* board pose,
* visibility,
* detected IDs,
* optional orientation diagnostics,
* TF transforms.

### 6.7 Closed-loop following

We used the board pose to drive robot motion:

* move closer if the board is too far,
* move back if it is too close,
* rotate to re-center the board,
* stop if the board disappears.

This means the work completed here spans:
**calibration → board modeling → image transport integration → detection → pose estimation → ROS publication → tracking/following control → real robot testing**

---

## 7. Basis in Prior Work

This repository is **based on and extends** the prior board-pose repository:

**Reference repository:**
`Mobile-Robots-UGV/turtlebot4-oakd-aruco-board-ros2`

That prior work provides the board-pose estimation baseline:

* compressed image subscription,
* ArUco board detection,
* pose estimation,
* visibility output,
* marker ID output,
* and TF publication.

Our work builds on that foundation and extends it toward a more complete Milestone 2 system by adding:

* tracking-oriented topic usage,
* follower control,
* robot command generation,
* hardware-tested following behavior,
* and integration into the broader SmartFollower & Tracker project direction.

---

## 8. Coordinate Frame Convention

All board pose values are interpreted in the camera frame.

### Camera-frame meaning

* `+X`: board is to the right of the camera center
* `+Y`: board is below the camera center
* `+Z`: board is in front of the camera

### Controller usage

* `x` is used for angular correction
* `z` is used for linear distance regulation
* `y` is currently not used in the simple follower controller

This choice keeps the control law simple and directly tied to the perception output.

---

## 9. Software and Hardware Stack

### Hardware

* TurtleBot 4
* OAK-D camera
* printed 4-marker ArUco board

### Software

* Ubuntu 24.04 LTS
* ROS 2 Jazzy
* Python 3
* OpenCV ArUco
* NumPy
* `tf2_ros`

---

## 10. Installation

## 10.1 Clone into a ROS 2 workspace

```bash
mkdir -p ~/ros2_ws/src
cd ~/ros2_ws/src
git clone https://github.com/Mobile-Robots-UGV/turtlebot4-aruco-board-following-ros2.git
```

## 10.2 Build

```bash
cd ~/ros2_ws
source /opt/ros/jazzy/setup.bash
colcon build --symlink-install
source ~/ros2_ws/install/setup.bash
```

---

## 11. Running the System

## 11.1 Launch board pose estimation

```bash
export ROS_DOMAIN_ID=9
source /opt/ros/jazzy/setup.bash
source ~/ros2_ws/install/setup.bash
ros2 launch board_pose_ros board_pose.launch.py
```

## 11.2 Launch follower controller

In a second terminal:

```bash
export ROS_DOMAIN_ID=9
source /opt/ros/jazzy/setup.bash
source ~/ros2_ws/install/setup.bash
ros2 launch board_follower_ros board_follower.launch.py
```

---

## 12. Important Topics

### Camera input

* `/robot_09/oakd/rgb/image_raw/compressed`

### Perception outputs

* `/robot_09/board_pose`
* `/robot_09/board_visible`
* `/robot_09/board_used_ids`
* `/robot_09/board_rpy`
* `/tf`

### Robot command output

* `/robot_09/cmd_vel`

---

## 13. Expected Behavior

When the board is visible:

* the robot estimates the board pose in real time,
* turns to keep the board near the image center,
* and moves to maintain the desired stand-off distance.

When the board is absent:

* the controller stops the robot after a short timeout.

This gives a basic but functional target-following behavior on real hardware.

---

## 14. Validation Summary

At this stage, we have demonstrated:

* successful camera calibration use in pose estimation,
* successful OAK-D integration on TurtleBot 4,
* successful detection of the configured ArUco board,
* real-time pose estimation on hardware,
* ROS topic publication for tracking and debugging,
* and closed-loop following using those outputs.

This confirms that the project has progressed beyond a perception-only demonstration and now includes the core sensing-and-following behavior required for SmartFollower & Tracker.

---

## 15. Connection to Assignment Goals

This repository addresses a central portion of the SmartFollower & Tracker assignment goals by providing:

* target sensing,
* real-time target-relative pose estimation,
* autonomous target following,
* and a reusable ROS 2 integration layer for future system expansion.

It does **not** yet claim completion of the full project scope such as:

* full obstacle-aware pursuit,
* global planning,
* reconstruction / mapping output,
* or fused state estimation.

Instead, it should be viewed as the **mid-point hardware perception and following subsystem** that future milestones can build on.

---

## 16. Next To-Do

The next major development steps are:

### 16.1 EKF-based state estimation

Add an EKF layer to improve robustness and smoothness by fusing board detections over time and supporting more stable target tracking under partial occlusion or noisy detections.

### 16.2 Simulation integration

Integrate with:

`https://github.com/Mobile-Robots-UGV/aruco-simulation-gazebo-rviz`

This will support:

* repeatable simulation testing,
* RViz/Gazebo validation,
* controller tuning before hardware runs,
* and smoother development of recovery / tracking logic.

### 16.3 Broader system integration

Connect this repository more tightly with the larger SFT stack for:

* recovery-aware tracking logic,
* obstacle interaction,
* mapping and reconstruction,
* and evidence logging.

---

## 17. Acknowledgment

This repository is based on prior ArUco board-pose work developed in:

`https://github.com/Mobile-Robots-UGV/turtlebot4-oakd-aruco-board-ros2`

Our contribution extends that baseline toward a more complete SmartFollower & Tracker hardware pipeline by integrating pose estimation with tracking-oriented outputs and real robot following behavior.

---

## 18. Authors / Team

* Tatwik Meesala
* Prajjwal
* Lu Yan Tan

