# ROS 2 Assignment: Robotic Arm — URDF, Simulation and Hardware Control
 
**Course:** Robotics, Advanced ROS 2
**ROS 2 distribution:** Jazzy (Ubuntu 24.04) with Gazebo (`gz sim`)
 
A complete ROS 2 project that models a 4-joint robotic arm in URDF, visualizes it in RViz2, simulates it in Gazebo, drives it with `trajectory_msgs/JointTrajectory` messages, and bridges the same commands to real servo motors through a microcontroller. A single command published on `/arm_controller/joint_trajectory` moves the arm in **Gazebo, RViz2 and the real servos at the same time**.
 
## Team
 
| Name | ID |
|------|----|
| Youssif Ahmed | 9522 |
| Yahia Haythem | 9613 |
| Adham Ramadan| 9598|
 
## Repository contents
```
<design_lab_assignment2>/
├── README.md
├── .gitignore
├── firmware/
│   └── arm_servo/
│       └── arm_servo.ino            # Microcontroller sketch
├── arm_bringup/                 # Gazebo simulation bringup (ament_cmake)
│   ├── config/                  # Bridge / controller configuration
│   ├── launch/
│   │   └── sim.launch.py
│   ├── worlds/
│   │   └── arm_world.sdf
│   ├── CMakeLists.txt
│   └── package.xml
├── arm_control/                 # Python nodes (ament_python)
│   ├── arm_control/
│   │   ├── __init__.py
│   │   ├── hardware_bridge.py
│   │   ├── slider_gui.py
│   │   └── trajectory_publisher.py
│   ├── resource/
│   │   └── arm_control
│   ├── package.xml
│   ├── setup.cfg
│   └── setup.py
└── arm_description/             # Robot model and RViz2 (ament_cmake)
    ├── launch/
    │   └── display.launch.py
    ├── rviz/
    │   └── arm.rviz
    ├── urdf/
    │   └── arm.urdf.xacro
    ├── CMakeLists.txt
    └── package.xml
```

 
This repository contains only source packages (no `build/`, `install/` or `log/` folders).
 
---
 
## The arm
 
Dimensions come from Figure 1 of the assignment. Each link is modelled as a simple box or cylinder.
 
| Link | Dimension | Description |
|------|-----------|-------------|
| `base_link` | 8 cm | Height from the working plane |
| `L1` | 12 cm | Link height |
| `L2` | 15 cm | Segment connecting L1 to L3 |
| `L3` | 9 cm | Segment leading to the end effector |
| `end_effector` | 6 cm | From L3 to the end-effector tip (gripper) |
 
**Kinematic chain:**
`base_link → joint1 → L1 → joint2 → L2 → joint3 → L3 → joint4 → end_effector`
 
| Joint | Type | Parent → Child | Axis | Limits (rad) |
|-------|------|----------------|------|--------------|
| `joint1` | revolute | `base_link` → `L1` | z | `0` to `3.14` |
| `joint2` | revolute | `L1` → `L2` | y | `0` to `3.14` |
| `joint3` | revolute | `L2` → `L3` | y | `0` to `3.14` |
| `joint4` | revolute | `L3` → `end_effector` | y | `0` to `3.14` |
 
> Adjust the axes and limits above to match your final URDF. Every link has `<visual>`, `<collision>` and `<inertial>` tags.
 
## Package descriptions
 
| Package | Node / File | Description |
|---------|-------------|-------------|
| `arm_description` | `arm.urdf.xacro` | Robot model: 4 revolute joints plus fixed end-effector link, with visual, collision and inertial tags. |
| `arm_description` | `display.launch.py` | Starts `robot_state_publisher` and RViz2 (RobotModel display, fixed frame `base_link`). |
| `arm_bringup` | `sim.launch.py` | Starts `gz sim` with the world, spawns the URDF, starts `ros_gz_bridge` and the arm controller. Feeds `/joint_states` back to ROS 2. |
| `arm_control` | `trajectory_publisher.py` | Python node publishing `JointTrajectory` messages to `/arm_controller/joint_trajectory`. |
| `arm_control` | `slider_gui.py` | GUI with one slider per joint that publishes to `/arm_controller/joint_trajectory`. |
| `arm_hardware` | `hardware_bridge.py` | Subscribes to `/arm_controller/joint_trajectory`, converts radians to servo degrees, clamps, and sends them to the microcontroller. |
 
---
 
## Dependencies
 
```bash
sudo apt update
sudo apt install ros-jazzy-ros-gz ros-jazzy-ros-gz-bridge ros-jazzy-ros-gz-sim \
  ros-jazzy-robot-state-publisher ros-jazzy-joint-state-publisher-gui \
  ros-jazzy-xacro ros-jazzy-rviz2 ros-jazzy-ros2-control ros-jazzy-ros2-controllers \
  ros-jazzy-gz-ros2-control
pip install pyserial --break-system-packages
```
 
Firmware: Arduino IDE (or PlatformIO) with the `Servo` library (bundled with the Arduino IDE).
 
## Build
 
```bash
source /opt/ros/jazzy/setup.bash
mkdir -p ~/ros2_ws/src && cd ~/ros2_ws/src
git clone https://github.com/Youssif-Ahmed/design_lab_assignment2.git .
cd ~/ros2_ws
rosdep install --from-paths src --ignore-src -r -y
colcon build
source install/setup.bash
```
 
> **Note:** Every new terminal session requires `source ~/ros2_ws/install/setup.bash` before running any ROS 2 commands for these packages.
 
> **Note:** If the clone into `src` fails, clone elsewhere and copy the package folders directly into `~/ros2_ws/src`.
 
---
 
## How to run each part
 
### Part 1: URDF in RViz2
Shows the robot model with `robot_state_publisher` and a joint slider window:
```bash
ros2 launch arm_description display.launch.py
```
 
### Part 2: Gazebo + RViz2 simulation
Starts `gz sim`, spawns the arm, bridges topics, and opens RViz2 following `/joint_states`:
```bash
ros2 launch arm_bringup sim.launch.py
```
 
### Part 3: Publisher node (test with preset joint angles)
Publishes a trajectory to `/arm_controller/joint_trajectory`. The arm moves in both Gazebo and RViz2:
```bash
ros2 run arm_control trajectory_publisher
```
 
### Part 4: Hardware bridge
Connect the microcontroller, upload the firmware, make sure to close the serial monitor in the arduino IDE, then run:
```bash
ros2 run arm_hardware hardware_bridge 
```
 
### Part 5: Start Simulation
Starts simulation, RViz2 and the slider GUI together:
```bash
ros2 launch arm_bringup sim.launch.py
```
 
---
 
## Commands to try every requirement
 
Open a separate terminal, source your workspace, and use the commands below.
 
### 1. Check the URDF
```bash
check_urdf <(xacro ~/ros2_ws/src/arm_description/urdf/arm.urdf.xacro)
ros2 run tf2_tools view_frames
```
 
### 2. Send a manual trajectory
Commands the 4 Joints to 1.0 rad within 2 seconds:
```bash
ros2 topic pub --once /arm_controller/joint_trajectory trajectory_msgs/msg/JointTrajectory "{joint_names: ['joint1','joint2','joint3','joint4'], points: [{positions: [1.0, 1.0,1.0,1.0], time_from_start: {sec: 2, nanosec: 0}}]}"

```
 
### 3. Verify joint states
```bash
ros2 topic echo /joint_states
```

### 4. Check the angles sent to the arduino 
```bash
ros2 topic echo arduinodegrees
```

 
### 5. Run the GUI (with out the launch file)
```bash
ros2 run arm_control slider_gui
```
Moving a slider publishes to `/arm_controller/joint_trajectory`, which moves Gazebo, RViz2 and the real servos.
 
### 5. Check the topic graph
```bash
ros2 topic list
ros2 topic info /arm_controller/joint_trajectory
rqt_graph
```
 
---
 
## Hardware
 
### Architecture
 
```
ROS 2 PC  ──(USB serial)──►  Microcontroller  ──(PWM)──►  Servo motors
```
 
1. `hardware_bridge` subscribes to `/arm_controller/joint_trajectory`.
2. It converts joint angles from radians to degrees, maps them to the servo range (0–180°) and clamps them.
3. It sends the result over the transport to the microcontroller.
4. The firmware parses the message and drives the servos via PWM.
 
### Transport and message format
 
| Item | Choice |
|------|--------|
| Transport | USB serial (`pyserial`), 115200 baud |
| Message format | Plain text, one line per command, newline terminated |
| Format | `<angle_servo1>,<angle_servo2>\n` (integer degrees, 0–180) |
| Example | `90,45\n` sets servo 1 to 90° and servo 2 to 45° |
| Angle conversion | `deg = clamp(degrees(rad), 0, 180)` |
 
> Replace this section with your actual choice if you use Wi-Fi, Bluetooth or micro-ROS.
 
### Joint to servo mapping
 
| ROS joint | Servo | Role |
|-----------|-------|------|
| `joint1` | Servo 1 | Base rotation |
| `joint2` | Servo 2 | Arm joint |
| `joint3` | Servo 3 | Arm joint |
| `joint4` | Servo 4 | Arm joint |
 
### Wiring
 
| Board pin | Connects to |
|-----------|-------------|
| D3 (PWM) | Servo 1 signal wire (base rotation) |
| D5 (PWM) | Servo 2 signal wire (arm joint) |
| D6 (PWM) | Servo 3 signal wire (arm joint) |
| D9 (PWM) | Servo 4 signal wire (arm joint) |
| 5V (external supply) | Servo power (red wires) |
| GND | Servo ground (brown/black wires), **shared with the external supply ground** |
 
> Power the servos from a suitable external supply, not from the board, and share a common ground with the board. Update the pins to match your board.
 
### Uploading the firmware
 
1. Open `firmware/arm_servo/arm_servo.ino` in the Arduino IDE.
2. Select your board and port.
3. Upload.
4. Close the Serial Monitor before starting `hardware_bridge`, since it needs the port.
 
---
 
## Full pipeline demo
 
```
GUI sliders ─► /arm_controller/joint_trajectory ─┬─► Gazebo (gz sim)
                                                  ├─► RViz2 (via /joint_states)
                                                  └─► hardware_bridge ─► serial ─► servos
```
 
