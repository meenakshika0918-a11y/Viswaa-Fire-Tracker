# Viswaa Fire Tracker

### Real-Time Fire Detection and Distance Estimation Using ROS 2 and Orbbec Femto Bolt

![ROS 2](https://img.shields.io/badge/ROS-2%20Humble-blue)
![Ubuntu](https://img.shields.io/badge/Ubuntu-22.04-orange)
![Python](https://img.shields.io/badge/Python-3.10-yellow)
![YOLO](https://img.shields.io/badge/Detection-YOLO-green)
![Camera](https://img.shields.io/badge/Camera-Orbbec%20Femto%20Bolt-purple)

## 1. Project Overview

**Viswaa Fire Tracker** is a real-time fire detection and distance estimation system developed using ROS 2, Python, YOLO object detection, and an Orbbec Femto Bolt RGB-D camera.

The system processes synchronized RGB and depth images to detect fire, identify its bounding-box centre, and estimate the distance using depth information.

When fire is detected, the system:

- Detects fire using a trained YOLO model.
- Identifies the bounding-box centre of the detected object.
- Extracts depth information from the corresponding image region.
- Estimates the distance in metres and centimetres.
- Displays a fire warning in the terminal.
- Publishes annotated images through ROS 2.
- Publishes distance and 3D position information.
- Saves fire detection events in a JSON file.

### Main Features

| Feature | Description |
|---|---|
| Fire Detection | YOLO-based real-time fire detection |
| Human Detection | Detects human class |
| Smoke Detection | Detects smoke class |
| RGB Processing | Processes camera colour images |
| Depth Processing | Extracts depth information |
| Distance Estimation | Calculates distance in metres |
| Terminal Warning | Displays fire detection warning |
| ROS 2 Integration | Publishes detection outputs |
| JSON Logging | Stores detection information |
| Visualization | Displays annotated camera images |

## 2. System Architecture

```text
                  ORBBEC FEMTO BOLT
                          |
                 +--------+--------+
                 |                 |
             RGB Image         Depth Image
                 |                 |
                 +--------+--------+
                          |
                  ROS 2 Subscribers
                          |
                 Approximate Time
                  Synchronization
                          |
                   YOLO Detection
                          |
                +---------+---------+
                |         |         |
               Fire     Human     Smoke
                |
          Bounding Box
                |
        Detection Centre Point
                |
         Depth Processing
                |
        Distance Calculation
                |
        +-------+--------+----------------+
        |                |                |
   Terminal Warning  ROS 2 Topics     JSON Logger
        |                |                |
   Fire Detected     Annotated Image  Timestamp
   Distance (m)      Distance         Confidence
   Distance (cm)     3D Position      Distance
```

## 3. Hardware Requirements

| Component | Requirement |
|---|---|
| Computer | Ubuntu-compatible computer |
| RGB-D Camera | Orbbec Femto Bolt |
| USB Connection | USB 3.0 recommended |

CPU inference is supported. GPU acceleration is optional.

## 4. Software Requirements

The development environment uses the following software:

| Software | Version |
|---|---|
| Operating System | Ubuntu 22.04 LTS |
| ROS 2 | Humble |
| Python | 3.10 |
| OpenCV | Python OpenCV |
| NumPy | Compatible Python version |
| PyTorch | CPU-compatible installation in current setup |
| Ultralytics | YOLO inference |
| Orbbec SDK | SDK v2 compatible with Femto Bolt |
| Orbbec ROS 2 Driver | OrbbecSDK_ROS2 |
| Build System | Colcon |
| Version Control | Git |

## 5. Repository Structure

The project uses a standard ROS 2 workspace layout.

```text
viswaa_fire_tracker/
|
+-- best/                              # Existing root-level directory
|
+-- build/                             # Generated build files
|
+-- fire_distance_log.json             # Runtime detection records
|
+-- install/                           # Generated ROS 2 installation
|
+-- log/                               # Colcon build logs
|
+-- src/
    └── fire_distance_tracker
    ├── config
    │   └── fire_detection.yaml
    ├── fire_distance_tracker
    │   ├── depth_processor.py
    │   ├── fire_detection_node.py
    │   ├── __init__.py
    │   ├── model_inference.py
    │   └── __pycache__
    │       ├── depth_processor.cpython-310.pyc
    │       ├── fire_detection_node.cpython-310.pyc
    │       ├── __init__.cpython-310.pyc
    │       └── model_inference.cpython-310.pyc
    ├── launch
    │   └── fire_detection.launch.py
    ├── models
    │   └── best.pt
    ├── package.xml
    ├── resource
    │   └── fire_distance_tracker
    ├── setup.cfg
    ├── setup.py
    └── test
        ├── test_copyright.py
        ├── test_flake8.py
        └── test_pep257.py

```

### Important Files

**fire_detection_node.py**

Main ROS 2 node responsible for:

- RGB and depth subscriptions.
- Image synchronization.
- YOLO detection.
- Fire detection processing.
- Distance calculation.
- Terminal warning output.
- JSON event logging.
- Publishing ROS 2 messages.

**model_inference.py**

Loads the trained YOLO model and performs object detection.

**depth_processor.py**

Processes depth images and estimates the distance corresponding to detected bounding boxes.

**fire_detection.yaml**

Stores configuration parameters, including model path, confidence threshold, depth scale, and camera topics.

**fire_detection.launch.py**

Launches the fire detection ROS 2 node.

**best.pt**

Trained YOLO model weights.

**fire_distance_log.json**

Stores fire detection events, timestamps, confidence values, and distance measurements.

**Note:** The root-level `best/` directory is present in the current workspace. Its contents should be inspected before deciding whether it needs to be included in Git.

## 6. ROS 2 Dependencies

Install ROS 2 Humble following the official installation guide:

https://docs.ros.org/en/humble/Installation.html

Install required system dependencies:

```bash
sudo apt update

sudo apt install -y \
    ros-humble-desktop \
    ros-humble-cv-bridge \
    ros-humble-message-filters \
    ros-humble-image-transport \
    ros-humble-sensor-msgs \
    ros-humble-geometry-msgs \
    ros-humble-std-msgs \
    ros-humble-rqt-image-view \
    python3-colcon-common-extensions \
    python3-rosdep \
    python3-pip \
    python3-venv \
    python3-opencv \
    python3-numpy \
    git \
    build-essential \
    cmake
```

Source ROS 2:

```bash
source /opt/ros/humble/setup.bash
```

## 7. Python Environment Setup

The project uses a separate Python virtual environment to manage deep learning and image processing libraries.

### 7.1 Create a virtual environment

```bash
python3 -m venv ~/fire_env
```

### 7.2 Activate the environment

```bash
source ~/fire_env/bin/activate
```

### 7.3 Upgrade pip

```bash
pip install --upgrade pip
```

### 7.4 Install Python libraries

```bash
pip install numpy opencv-python ultralytics
```

PyTorch is required by Ultralytics. Install the CPU or CUDA build appropriate for your system if it is not already available.

For a CPU-only installation, use the official PyTorch installation selector:

https://pytorch.org/get-started/locally/

### 7.5 Verify Python libraries

```bash
python3 -c "import numpy; print('NumPy OK')"

python3 -c "import cv2; print('OpenCV OK')"

python3 -c "import torch; print('PyTorch:', torch.__version__)"

python3 -c "import ultralytics; print('Ultralytics:', ultralytics.__version__)"
```

### 7.6 Deactivate the environment

```bash
deactivate
```

## 8. Orbbec Femto Bolt SDK and ROS 2 Driver Installation

The Orbbec camera software is maintained separately from the Viswaa Fire Tracker application.

The recommended approach is to maintain the Orbbec SDK/ROS 2 driver in its own workspace.

This keeps the camera driver independent of the fire detection application.

### 8.1 Separate Workspace Architecture

```text
/home/$USER/
|
+-- viswaa_fire_tracker/
|   |
|   +-- src/
|   |   +-- fire_distance_tracker/
|   |
|   +-- build/
|   +-- install/
|   +-- log/
|   +-- README.md
|
+-- orbbec_ws/
|   |
|   +-- src/
|   |   +-- OrbbecSDK_ROS2/
|   |
|   +-- build/
|   +-- install/
|   +-- log/
|
+-- fire_env/
```

### 8.2 Official Orbbec Resources

Orbbec SDK v2:

https://github.com/orbbec/OrbbecSDK_v2

Orbbec ROS 2 driver:

https://github.com/orbbec/OrbbecSDK_ROS2

Orbbec SDK documentation:

https://orbbec.github.io/OrbbecSDK_v2/

Orbbec ROS 2 releases:

https://github.com/orbbec/OrbbecSDK_ROS2/releases

### 8.3 Standalone Orbbec SDK Installation

The standalone SDK is available separately from the ROS 2 wrapper.

Download the appropriate Linux SDK v2 release from:

https://github.com/orbbec/OrbbecSDK_v2/releases

Select the Linux x86_64 package compatible with Ubuntu 22.04 and Femto Bolt.

If the release provides a `.deb` package, install it using:

```bash
cd ~/Downloads

sudo dpkg -i <downloaded_orbbec_sdk_package>.deb
```

Resolve missing package dependencies if required:

```bash
sudo apt --fix-broken install
```

Check installed Orbbec packages:

```bash
dpkg -l | grep -i orbbec
```

**Important:** The standalone SDK is not the ROS 2 camera driver. The `orbbec_camera` ROS 2 package is needed to publish camera images and camera information as ROS 2 topics. The ROS 2 wrapper has its own SDK integration and installation procedure. Follow the official wrapper instructions for compatible versions.

### 8.4 Install Orbbec ROS 2 Driver Dependencies

Source ROS 2 Humble:

```bash
source /opt/ros/humble/setup.bash

export ROS_DISTRO=humble
```

Install the dependencies listed by the official Orbbec ROS 2 wrapper:

```bash
sudo apt update

sudo apt install -y \
    libgflags-dev \
    nlohmann-json3-dev \
    ros-humble-image-transport \
    ros-humble-image-transport-plugins \
    ros-humble-compressed-image-transport \
    ros-humble-image-publisher \
    ros-humble-camera-info-manager \
    ros-humble-diagnostic-updater \
    ros-humble-diagnostic-msgs \
    ros-humble-statistics-msgs \
    ros-humble-xacro \
    ros-humble-backward-ros \
    libdw-dev \
    libssl-dev \
    mesa-utils \
    libgl1 \
    libgoogle-glog-dev
```

### 8.5 Create a Separate Orbbec Workspace

```bash
mkdir -p ~/orbbec_ws/src

cd ~/orbbec_ws/src
```

Clone the official ROS 2 driver:

```bash
git clone https://github.com/orbbec/OrbbecSDK_ROS2.git
```

Select the v2 branch:

```bash
cd OrbbecSDK_ROS2

git checkout v2-main
```

The v2 wrapper supports ROS 2 Humble and provides a Femto Bolt launch file.

### 8.6 Install ROS 2 Dependencies

```bash
cd ~/orbbec_ws

source /opt/ros/humble/setup.bash

rosdep update

rosdep install --from-paths src --ignore-src -r -y
```

### 8.7 Build Orbbec ROS 2 Driver

```bash
cd ~/orbbec_ws

source /opt/ros/humble/setup.bash

colcon build \
    --event-handlers console_direct+ \
    --cmake-args -DCMAKE_BUILD_TYPE=Release
```

Source the workspace:

```bash
source ~/orbbec_ws/install/setup.bash
```

### 8.8 Configure USB Permissions

For a source installation, install the Orbbec udev rules:

```bash
cd ~/orbbec_ws/src/OrbbecSDK_ROS2/orbbec_camera/scripts

sudo bash install_udev_rules.sh
```

Reload the rules:

```bash
sudo udevadm control --reload-rules

sudo udevadm trigger
```

Disconnect and reconnect the camera.

Do not launch the ROS 2 camera node using `sudo`.

### 8.9 Verify Orbbec ROS 2 Installation

```bash
source /opt/ros/humble/setup.bash

source ~/orbbec_ws/install/setup.bash

ros2 pkg list | grep orbbec
```

Check camera connectivity:

```bash
ros2 run orbbec_camera list_devices_node
```

Launch Femto Bolt:

```bash
ros2 launch orbbec_camera femto_bolt.launch.py \
    depth_registration:=true
```

The `depth_registration` option is used to align depth data with the colour image for this application.

### 8.10 Verify Camera Topics

Open another terminal:

```bash
source /opt/ros/humble/setup.bash

source ~/orbbec_ws/install/setup.bash

ros2 topic list
```

Expected topics include:

```text
/camera/color/image_raw
/camera/color/camera_info
/camera/depth/image_raw
/camera/depth/camera_info
/camera/depth/image_unaligned
/camera/ir/image_raw
```

Check RGB image frequency:

```bash
ros2 topic hz /camera/color/image_raw
```

Check depth image frequency:

```bash
ros2 topic hz /camera/depth/image_raw
```

View the original camera feed:

```bash
ros2 run rqt_image_view rqt_image_view
```

Select:

```text
/camera/color/image_raw
```

## 9. Fire Tracker Configuration

Configuration file:

```text
src/fire_distance_tracker/config/fire_detection.yaml
```

Current configuration:

```yaml
fire_detection_node:
  ros__parameters:
    model_path: "/home/mka/viswaa_fire_tracker/src/fire_distance_tracker/models/best.pt"
    confidence: 0.40
    depth_scale: 0.001

    rgb_topic: "/camera/color/image_raw"
    depth_topic: "/camera/depth/image_raw"
    camera_info_topic: "/camera/color/camera_info"
```

### Parameter Description

| Parameter | Description |
|---|---|
| `model_path` | Location of trained YOLO weights |
| `confidence` | Minimum detection confidence |
| `depth_scale` | Conversion factor for raw depth units |
| `rgb_topic` | RGB image input |
| `depth_topic` | Depth image input |
| `camera_info_topic` | Camera calibration information |

**Important:** The current model path is specific to the development machine. Update it when using a different installation directory. The depth scale must match the units of the camera's depth image and the implementation in `depth_processor.py`.

## 10. Build the Fire Tracker Package

Navigate to the project root:

```bash
cd ~/viswaa_fire_tracker
```

Source ROS 2:

```bash
source /opt/ros/humble/setup.bash
```

Install package dependencies:

```bash
rosdep install --from-paths src --ignore-src -r -y
```

Build:

```bash
colcon build \
    --packages-select fire_distance_tracker \
    --symlink-install
```

Source the workspace:

```bash
source ~/viswaa_fire_tracker/install/setup.bash
```

Verify the package:

```bash
ros2 pkg list | grep fire_distance_tracker
```

## 11. Running the Complete System

The camera and fire detection application must run in separate terminals.

### Terminal 1: Start Orbbec Femto Bolt

```bash
source /opt/ros/humble/setup.bash

source ~/orbbec_ws/install/setup.bash

ros2 launch orbbec_camera femto_bolt.launch.py \
    depth_registration:=true
```

Wait until the camera starts publishing RGB and depth images.

### Terminal 2: Start Fire Detection

Activate the Python environment:

```bash
source ~/fire_env/bin/activate
```

Source ROS 2:

```bash
source /opt/ros/humble/setup.bash
```

Source the Orbbec workspace:

```bash
source ~/orbbec_ws/install/setup.bash
```

Source the fire tracker workspace:

```bash
source ~/viswaa_fire_tracker/install/setup.bash
```

Set Python library path:

```bash
export PYTHONPATH="$HOME/fire_env/lib/python3.10/site-packages:$PYTHONPATH"
```

Launch the fire detection node:

```bash
ros2 launch fire_distance_tracker fire_detection.launch.py
```

Expected startup messages:

```text
[INFO] [fire_detection_node]: Fire detection node started

[INFO] [fire_detection_node]:
Loaded model: /home/mka/viswaa_fire_tracker/src/fire_distance_tracker/models/best.pt
```

### Terminal 3: Monitor and Visualize

Open the image viewer:

```bash
ros2 run rqt_image_view rqt_image_view
```

Select:

```text
/fire_tracker/annotated
```

Monitor distance:

```bash
ros2 topic echo /fire_tracker/distance
```

Monitor 3D position:

```bash
ros2 topic echo /fire_tracker/position
```

Check JSON logs:

```bash
cat ~/viswaa_fire_tracker/fire_distance_log.json
```

## 12. ROS 2 Topics

### Camera Input Topics

| Topic | Message Type | Description |
|---|---|---|
| `/camera/color/image_raw` | `sensor_msgs/msg/Image` | RGB image |
| `/camera/depth/image_raw` | `sensor_msgs/msg/Image` | Registered depth image |
| `/camera/color/camera_info` | `sensor_msgs/msg/CameraInfo` | RGB calibration information |
| `/camera/depth/camera_info` | `sensor_msgs/msg/CameraInfo` | Depth calibration information |

### Fire Tracker Output Topics

| Topic | Message Type | Description |
|---|---|---|
| `/fire_tracker/annotated` | `sensor_msgs/msg/Image` | Annotated detection image |
| `/fire_tracker/distance` | `std_msgs/msg/Float32` | Estimated distance in metres |
| `/fire_tracker/position` | `geometry_msgs/msg/PointStamped` | Estimated 3D position |

### Useful Commands

List topics:

```bash
ros2 topic list
```

Check annotated image frequency:

```bash
ros2 topic hz /fire_tracker/annotated
```

Check distance topic:

```bash
ros2 topic echo /fire_tracker/distance
```

Check 3D position:

```bash
ros2 topic echo /fire_tracker/position
```

Check RGB image frequency:

```bash
ros2 topic hz /camera/color/image_raw
```

## 13. Fire Detection and Terminal Warning

When the model detects a fire object, the node displays a warning in the terminal.

Example:

```text
+--------------------------------------+
|         WARNING: FIRE DETECTED!      |
+--------------------------------------+
| Status    : FIRE DETECTED            |
| Dist (m)  : 1.25 m                   |
| Dist (cm) : 125.00 cm                |
+--------------------------------------+
```

When valid depth information is unavailable, the system should display:

```text
+--------------------------------------+
|         WARNING: FIRE DETECTED!      |
+--------------------------------------+
| Status    : FIRE DETECTED            |
| Dist (m)  : DEPTH UNAVAILABLE        |
| Dist (cm) : DEPTH UNAVAILABLE        |
+--------------------------------------+
```

The warning is generated by the fire detection node.

## 14. JSON Detection Logging

The system stores detection events in a JSON file.

### JSON File Location

```text
~/viswaa_fire_tracker/fire_distance_log.json
```

The node creates the file when it initializes the logging mechanism if it does not already exist.

### Example JSON Output

```json
{
  "detections": [
    {
      "timestamp": "2026-12-11T17:00:00+05:30",
      "detection": "fire",
      "confidence": 0.923,
      "distance_m": 1.25,
      "distance_cm": 125.0
    }
  ]
}
```

### JSON Field Description

| Field | Description |
|---|---|
| `timestamp` | Date and time of detection |
| `detection` | Detected class |
| `confidence` | Model confidence |
| `distance_m` | Estimated distance in metres |
| `distance_cm` | Estimated distance in centimetres |

### View JSON File

```bash
cat ~/viswaa_fire_tracker/fire_distance_log.json
```

Open using VS Code:

```bash
code ~/viswaa_fire_tracker/fire_distance_log.json
```

The current implementation logs an event when fire is first detected or when the measured distance changes by the configured threshold. It does not save every camera frame.

## 15. Rebuilding After Code Changes

If only the fire detection package is modified:

```bash
cd ~/viswaa_fire_tracker

source /opt/ros/humble/setup.bash

colcon build \
    --packages-select fire_distance_tracker \
    --symlink-install

source install/setup.bash
```

If only the Orbbec ROS 2 driver is modified:

```bash
cd ~/orbbec_ws

source /opt/ros/humble/setup.bash

colcon build \
    --event-handlers console_direct+ \
    --cmake-args -DCMAKE_BUILD_TYPE=Release

source install/setup.bash
```

Both workspaces can be maintained independently.

## 16. Troubleshooting

### 16.1 Orbbec Camera Not Detected

Check USB connection:

```bash
lsusb
```

Check Orbbec devices:

```bash
source /opt/ros/humble/setup.bash

source ~/orbbec_ws/install/setup.bash

ros2 run orbbec_camera list_devices_node
```

Verify udev rules and reconnect the camera.

### 16.2 Camera Topics Not Available

```bash
ros2 node list

ros2 topic list
```

Ensure the camera driver is running.

### 16.3 No Annotated Image

```bash
ros2 topic hz /fire_tracker/annotated
```

Check that the fire detection node and camera driver are both running.

### 16.4 RGB and Depth Image Dimensions Do Not Match

Launch the camera with:

```bash
ros2 launch orbbec_camera femto_bolt.launch.py \
    depth_registration:=true
```

Verify that registered depth and RGB images have matching dimensions before processing.

### 16.5 YOLO Model Not Found

```bash
ls -lh ~/viswaa_fire_tracker/src/fire_distance_tracker/models/best.pt
```

Check the `model_path` in the YAML configuration.

### 16.6 NumPy Not Defined

Make sure the main Python node contains:

```python
import numpy as np
```

### 16.7 Python Library Import Errors

Activate the virtual environment:

```bash
source ~/fire_env/bin/activate
```

Check libraries:

```bash
python3 -c "import numpy, cv2, torch, ultralytics; print('All imports successful')"
```

### 16.8 JSON File Not Created

```bash
ls -lh ~/viswaa_fire_tracker/fire_distance_log.json
```

Check node startup logs and ensure the node has permission to write to the workspace directory.

### 16.9 No Distance Measurement

Check:

```bash
ros2 topic hz /camera/depth/image_raw
```

Verify depth registration, image dimensions, valid depth pixels, and the configured depth scale.

## 17. Stopping the System

Stop the fire detection node:

```text
Ctrl + C
```

Stop the Orbbec camera driver:

```text
Ctrl + C
```

Previously saved JSON records remain available.


## 18. Important Safety Note

This project is intended for research, development, and demonstration.

RGB-D cameras may not obtain reliable depth measurements directly from flames. The reported distance can represent background surfaces or other objects visible behind the fire.

Therefore:

- Do not treat the estimated distance as a certified measurement.
- Do not use this prototype as the only fire alarm or safety mechanism.
- Use certified fire detection and protection equipment for real-world safety applications.

## 19. License

This project is licensed under the Apache License 2.0.

## 20. References

- ROS 2 Humble: https://docs.ros.org/en/humble/
- Orbbec SDK v2: https://github.com/orbbec/OrbbecSDK_v2
- Orbbec ROS 2 Driver: https://github.com/orbbec/OrbbecSDK_ROS2
- Orbbec SDK Documentation: https://orbbec.github.io/OrbbecSDK_v2/
- Ultralytics: https://docs.ultralytics.com/
- PyTorch: https://pytorch.org/
- OpenCV: https://opencv.org/

---

**Project Name:** Viswaa Fire Tracker

**Framework:** ROS 2 Humble

**Camera:** Orbbec Femto Bolt

**Object Detection:** YOLO

**Distance Estimation:** RGB-D Depth Processing

**Programming Language:** Python

**Build System:** Colcon

**Application Type:** Real-Time Fire Detection and Distance Estimation
