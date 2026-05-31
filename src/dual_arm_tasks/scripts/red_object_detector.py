#!/usr/bin/env python3

import cv2
import numpy as np
import rospy
from cv_bridge import CvBridge, CvBridgeError
from geometry_msgs.msg import Point, PointStamped
from sensor_msgs.msg import CameraInfo, Image


class RedObjectDetector:
    def __init__(self):
        self.bridge = CvBridge()
        self.depth_image = None
        self.depth_encoding = None
        self.camera_info = None

        self.low_1 = np.array(rospy.get_param("~red_low_1", [0, 90, 70]), dtype=np.uint8)
        self.high_1 = np.array(rospy.get_param("~red_high_1", [10, 255, 255]), dtype=np.uint8)
        self.low_2 = np.array(rospy.get_param("~red_low_2", [170, 90, 70]), dtype=np.uint8)
        self.high_2 = np.array(rospy.get_param("~red_high_2", [180, 255, 255]), dtype=np.uint8)
        self.min_area = rospy.get_param("~min_area_pixels", 500)
        self.depth_window = rospy.get_param("~depth_window_pixels", 7)

        color_topic = rospy.get_param("~color_topic", "/camera/color/image_raw")
        depth_topic = rospy.get_param("~depth_topic", "/camera/aligned_depth_to_color/image_raw")
        info_topic = rospy.get_param("~camera_info_topic", "/camera/color/camera_info")

        self.annotated_pub = rospy.Publisher("/red_object/image", Image, queue_size=1)
        self.pixel_pub = rospy.Publisher("/red_object/pixel", Point, queue_size=1)
        self.point_pub = rospy.Publisher("/red_object/point_camera", PointStamped, queue_size=1)

        rospy.Subscriber(depth_topic, Image, self.depth_callback, queue_size=1)
        rospy.Subscriber(info_topic, CameraInfo, self.info_callback, queue_size=1)
        rospy.Subscriber(color_topic, Image, self.color_callback, queue_size=1)
        rospy.loginfo("Listening for color=%s depth=%s camera_info=%s", color_topic, depth_topic, info_topic)

    def depth_callback(self, msg):
        try:
            self.depth_image = self.bridge.imgmsg_to_cv2(msg, desired_encoding="passthrough")
            self.depth_encoding = msg.encoding
        except CvBridgeError as exc:
            rospy.logwarn_throttle(3.0, "Depth conversion failed: %s", exc)

    def info_callback(self, msg):
        self.camera_info = msg

    def depth_at(self, u, v):
        if self.depth_image is None:
            return None
        radius = max(1, self.depth_window // 2)
        y0, y1 = max(0, v - radius), min(self.depth_image.shape[0], v + radius + 1)
        x0, x1 = max(0, u - radius), min(self.depth_image.shape[1], u + radius + 1)
        values = np.asarray(self.depth_image[y0:y1, x0:x1], dtype=np.float32)
        values = values[np.isfinite(values) & (values > 0)]
        if values.size == 0:
            return None
        depth = float(np.median(values))
        if self.depth_encoding in ("16UC1", "mono16"):
            depth *= 0.001
        return depth

    def camera_point(self, u, v, depth):
        if self.camera_info is None or depth is None:
            return None
        fx, fy = self.camera_info.K[0], self.camera_info.K[4]
        cx, cy = self.camera_info.K[2], self.camera_info.K[5]
        if fx == 0 or fy == 0:
            return None
        point = PointStamped()
        point.header.stamp = rospy.Time.now()
        point.header.frame_id = self.camera_info.header.frame_id
        point.point.x = (u - cx) * depth / fx
        point.point.y = (v - cy) * depth / fy
        point.point.z = depth
        return point

    def color_callback(self, msg):
        try:
            image = self.bridge.imgmsg_to_cv2(msg, desired_encoding="bgr8")
        except CvBridgeError as exc:
            rospy.logwarn_throttle(3.0, "Color conversion failed: %s", exc)
            return

        hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)
        mask = cv2.inRange(hsv, self.low_1, self.high_1) | cv2.inRange(hsv, self.low_2, self.high_2)
        kernel = np.ones((5, 5), np.uint8)
        mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel)
        mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel)
        contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

        valid = [contour for contour in contours if cv2.contourArea(contour) >= self.min_area]
        if valid:
            contour = max(valid, key=cv2.contourArea)
            x, y, width, height = cv2.boundingRect(contour)
            u, v = x + width // 2, y + height // 2
            depth = self.depth_at(u, v)
            point = self.camera_point(u, v, depth)

            pixel = Point(x=float(u), y=float(v), z=float(depth or 0.0))
            self.pixel_pub.publish(pixel)
            if point is not None:
                self.point_pub.publish(point)

            cv2.rectangle(image, (x, y), (x + width, y + height), (0, 255, 0), 2)
            label = "red u={} v={} depth={}".format(u, v, "{:.3f}m".format(depth) if depth else "waiting")
            cv2.putText(image, label, (x, max(24, y - 8)), cv2.FONT_HERSHEY_SIMPLEX, 0.65, (0, 255, 0), 2)
        else:
            cv2.putText(image, "red object not found", (20, 35), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 255), 2)

        self.annotated_pub.publish(self.bridge.cv2_to_imgmsg(image, encoding="bgr8"))


if __name__ == "__main__":
    rospy.init_node("red_object_detector")
    RedObjectDetector()
    rospy.spin()
