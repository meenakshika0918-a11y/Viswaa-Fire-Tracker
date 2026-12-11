import numpy as np
import os
import cv2
import json
from datetime import datetime

import rclpy
from rclpy.node import Node

from sensor_msgs.msg import Image, CameraInfo
from geometry_msgs.msg import PointStamped
from std_msgs.msg import Float32

from cv_bridge import CvBridge
from message_filters import Subscriber, ApproximateTimeSynchronizer

from .model_inference import FireModel
from .depth_processor import DepthProcessor


class FireDetectionNode(Node):

    def __init__(self):
        super().__init__('fire_detection_node')

        # Parameters
        self.declare_parameter(
            'model_path',
            os.path.expanduser(
                '~/viswaa_fire_tracker/src/fire_distance_tracker/models/best.pt'
            )
        )
        self.declare_parameter('confidence', 0.40)
        self.declare_parameter('depth_scale', 0.001)

        self.declare_parameter(
            'rgb_topic', '/camera/color/image_raw'
        )
        self.declare_parameter(
            'depth_topic', '/camera/depth/image_raw'
        )
        self.declare_parameter(
            'camera_info_topic', '/camera/color/camera_info'
        )

        model_path = self.get_parameter('model_path').value

        if not os.path.isfile(model_path):
            raise FileNotFoundError(
                f'Fire model not found: {model_path}'
            )

        confidence = float(
            self.get_parameter('confidence').value
        )

        # Model and image processing
        self.bridge = CvBridge()
        self.model = FireModel(model_path, confidence)

        self.depth_processor = DepthProcessor(
            depth_scale=float(
                self.get_parameter('depth_scale').value
            )
        )

        # Camera calibration
        self.fx = None
        self.fy = None
        self.cx = None
        self.cy = None

        # Fire warning control
        self.fire_was_detected = False
        self.last_fire_distance = None
        self.distance_change_threshold = 0.10

        # JSON log file
        self.json_file = os.path.expanduser(
            '~/viswaa_fire_tracker/fire_distance_log.json'
        )

        os.makedirs(
            os.path.dirname(self.json_file),
            exist_ok=True
        )

        if not os.path.exists(self.json_file):
            with open(self.json_file, 'w') as file:
                json.dump({"detections": []}, file, indent=4)

        # Camera information subscriber
        self.camera_info_sub = self.create_subscription(
            CameraInfo,
            self.get_parameter('camera_info_topic').value,
            self.camera_info_callback,
            10
        )

        # RGB and depth subscribers
        self.rgb_sub = Subscriber(
            self,
            Image,
            self.get_parameter('rgb_topic').value
        )

        self.depth_sub = Subscriber(
            self,
            Image,
            self.get_parameter('depth_topic').value
        )

        self.sync = ApproximateTimeSynchronizer(
            [self.rgb_sub, self.depth_sub],
            queue_size=10,
            slop=0.10
        )

        self.sync.registerCallback(self.image_callback)

        # ROS publishers
        self.image_pub = self.create_publisher(
            Image,
            '/fire_tracker/annotated',
            10
        )

        self.distance_pub = self.create_publisher(
            Float32,
            '/fire_tracker/distance',
            10
        )

        self.position_pub = self.create_publisher(
            PointStamped,
            '/fire_tracker/position',
            10
        )

        self.get_logger().info('Fire detection node started')
        self.get_logger().info(f'Loaded model: {model_path}')
        self.get_logger().info(
            f'JSON log file: {self.json_file}'
        )

    # Camera calibration
    def camera_info_callback(self, msg):

        self.fx = msg.k[0]
        self.fy = msg.k[4]
        self.cx = msg.k[2]
        self.cy = msg.k[5]

    # Terminal warning
    def display_fire_warning(self, distance=None):

        print("\n", flush=True)
        print("+--------------------------------------+", flush=True)
        print("|       WARNING: FIRE DETECTED!        |", flush=True)
        print("+--------------------------------------+", flush=True)

        if distance is not None and distance > 0:

            distance_cm = distance * 100.0

            print("|  Status    : FIRE DETECTED           |", flush=True)
            print(
                f"|  Dist (m)  : {distance:.2f} m"
                f"{' ' * max(0, 17 - len(f'{distance:.2f} m'))}|",
                flush=True
            )
            print(
                f"|  Dist (cm) : {distance_cm:.2f} cm"
                f"{' ' * max(0, 14 - len(f'{distance_cm:.2f} cm'))}|",
                flush=True
            )

        else:
            print("|  Status    : FIRE DETECTED           |", flush=True)
            print("|  Distance  : DEPTH UNAVAILABLE       |", flush=True)

        print("+--------------------------------------+", flush=True)
        print("\n", flush=True)

    # Save detection into JSON
    def save_distance_json(self, distance, confidence):

        record = {
            "timestamp": datetime.now().astimezone().isoformat(),
            "detection": "fire",
            "confidence": round(float(confidence), 3),
            "distance_m": round(float(distance), 3),
            "distance_cm": round(float(distance * 100.0), 2)
        }

        try:

            with open(self.json_file, 'r') as file:
                data = json.load(file)

            if not isinstance(data, dict):
                data = {"detections": []}

            if "detections" not in data:
                data["detections"] = []

            data["detections"].append(record)

            with open(self.json_file, 'w') as file:
                json.dump(data, file, indent=4)

            self.get_logger().info(
                f"Fire distance saved: {distance:.2f} m"
            )

        except (OSError, json.JSONDecodeError, KeyError) as error:

            self.get_logger().error(
                f"JSON save failed: {error}"
            )

    # Main RGB and depth callback
    def image_callback(self, rgb_msg, depth_msg):

        try:

            rgb = self.bridge.imgmsg_to_cv2(
                rgb_msg,
                desired_encoding='bgr8'
            )

            depth = self.bridge.imgmsg_to_cv2(
                depth_msg,
                desired_encoding='passthrough'
            )

            if depth.ndim != 2:

                self.get_logger().warning(
                    'Expected a single-channel depth image'
                )
                return

            if depth.shape[:2] != rgb.shape[:2]:

                self.get_logger().warning(
                    'RGB and depth are not aligned. '
                    'Enable depth-to-color registration.'
                )
                return

            # YOLO inference
            detections = self.model.detect(rgb)

            fire_found = False
            fire_distance = None
            fire_confidence = None

            for detection in detections:

                x1, y1, x2, y2 = detection['bbox']

                x1 = max(0, min(rgb.shape[1] - 1, int(x1)))
                x2 = max(0, min(rgb.shape[1] - 1, int(x2)))
                y1 = max(0, min(rgb.shape[0] - 1, int(y1)))
                y2 = max(0, min(rgb.shape[0] - 1, int(y2)))

                if x2 <= x1 or y2 <= y1:
                    continue

                label = str(detection['label'])
                confidence = float(detection['confidence'])

                is_fire = label.strip().lower() == 'fire'

                # Depth calculation
                distance = self.depth_processor.get_distance(
                    depth, x1, y1, x2, y2
                )

                center_x = (x1 + x2) // 2
                center_y = (y1 + y2) // 2

                if is_fire:

                    fire_found = True

                    if distance is not None and np.isfinite(distance) and distance > 0:

                        # Select the nearest valid fire detection.
                        if (
                            fire_distance is None
                            or distance < fire_distance
                        ):
                            fire_distance = float(distance)
                            fire_confidence = confidence

                # Bounding box colors
                box_color = (0, 0, 255) if is_fire else (0, 255, 0)

                cv2.rectangle(
                    rgb,
                    (x1, y1),
                    (x2, y2),
                    box_color,
                    2
                )

                cv2.circle(
                    rgb,
                    (center_x, center_y),
                    5,
                    (255, 0, 0),
                    -1
                )

                # Display detection information
                if distance is not None and np.isfinite(distance) and distance > 0:

                    distance_cm = distance * 100.0

                    text = (
                        f'{label} {confidence:.2f} | '
                        f'{distance:.2f} m | '
                        f'{distance_cm:.1f} cm'
                    )

                    # Publish distance for fire only.
                    if is_fire:

                        distance_msg = Float32()
                        distance_msg.data = float(distance)
                        self.distance_pub.publish(distance_msg)

                    # Publish 3D position for fire only.
                    if (
                        is_fire
                        and self.fx is not None
                        and self.fy is not None
                        and self.fx > 0
                        and self.fy > 0
                    ):

                        point = PointStamped()
                        point.header = rgb_msg.header

                        point.point.x = (
                            (center_x - self.cx)
                            * distance / self.fx
                        )

                        point.point.y = (
                            (center_y - self.cy)
                            * distance / self.fy
                        )

                        point.point.z = float(distance)

                        self.position_pub.publish(point)

                else:

                    text = (
                        f'{label} {confidence:.2f} | '
                        'Depth unavailable'
                    )

                cv2.putText(
                    rgb,
                    text,
                    (x1, max(25, y1 - 10)),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.55,
                    box_color,
                    2
                )

            # Terminal warning and JSON logging
            if fire_found:

                should_print = (
                    not self.fire_was_detected
                    or (
                        fire_distance is not None
                        and (
                            self.last_fire_distance is None
                            or abs(
                                fire_distance - self.last_fire_distance
                            ) >= self.distance_change_threshold
                        )
                    )
                )

                if should_print:

                    self.display_fire_warning(fire_distance)

                    if fire_distance is not None:

                        self.save_distance_json(
                            fire_distance,
                            fire_confidence
                        )

                    self.last_fire_distance = fire_distance

                self.fire_was_detected = True

            else:

                self.fire_was_detected = False
                self.last_fire_distance = None

            # Publish annotated image
            output = self.bridge.cv2_to_imgmsg(
                rgb,
                encoding='bgr8'
            )

            output.header = rgb_msg.header
            self.image_pub.publish(output)

        except Exception as error:

            self.get_logger().error(
                f'Image processing error: {error}'
            )


def main(args=None):

    rclpy.init(args=args)

    node = FireDetectionNode()

    try:
        rclpy.spin(node)

    except KeyboardInterrupt:
        pass

    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()

