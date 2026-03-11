#!/usr/bin/env python3

import rclpy
from rclpy.node import Node
from nav_msgs.msg import Odometry
from sensor_msgs.msg import LaserScan
import tf2_ros
import geometry_msgs.msg

class TransformBroadcaster(Node):
    def __init__(self):
        super().__init__('dynamic_transform_broadcaster')
        self.br = tf2_ros.TransformBroadcaster(self)

        # Subscription to Odometry and LaserScan topics
        self.odom_subscriber = self.create_subscription(Odometry, '/odom', self.odom_callback, 10)
        self.lidar_subscriber = self.create_subscription(LaserScan, '/scan', self.lidar_callback, 10)

        # Timer for publishing transforms
        self.timer = self.create_timer(0.1, self.publish_transforms)  # Publish at 10 Hz

        # Initialize transform data
        self.position = None
        self.orientation = None
        self.lidar_data = None

    def odom_callback(self, msg):
        # Extract position and orientation from the odometry message
        self.position = msg.pose.pose.position
        self.orientation = msg.pose.pose.orientation

    def lidar_callback(self, msg):
        # Store lidar scan data for future processing (if needed)
        self.lidar_data = msg
        self.get_logger().info(f"Received {len(msg.ranges)} lidar scan points")

    def publish_transforms(self):
        if self.position is not None and self.orientation is not None:
            # Create a TransformStamped message for map -> odom
            map_to_odom = geometry_msgs.msg.TransformStamped()
            map_to_odom.header.stamp = self.get_clock().now().to_msg()
            map_to_odom.header.frame_id = 'map'
            map_to_odom.child_frame_id = 'odom'
            map_to_odom.transform.translation.x = self.position.x
            map_to_odom.transform.translation.y = self.position.y
            map_to_odom.transform.translation.z = self.position.z
            map_to_odom.transform.rotation = self.orientation
            self.br.sendTransform(map_to_odom)

            # Create a TransformStamped message for odom -> base_link
            odom_to_base_link = geometry_msgs.msg.TransformStamped()
            odom_to_base_link.header.stamp = self.get_clock().now().to_msg()
            odom_to_base_link.header.frame_id = 'odom'
            odom_to_base_link.child_frame_id = 'base_link'
            odom_to_base_link.transform.translation.x = self.position.x
            odom_to_base_link.transform.translation.y = self.position.y
            odom_to_base_link.transform.translation.z = self.position.z
            odom_to_base_link.transform.rotation = self.orientation
            self.br.sendTransform(odom_to_base_link)

            # Publish base_link to wheel frames
            half_wheelbase = 0.6 / 2  # 60 cm to meters
            half_track = 0.54 / 2  # 54 cm to meters
            wheel_radius = 0.28 / 2  # 28 cm diameter -> 14 cm radius

            wheel_frames = [
                ('left_wheel_front', half_wheelbase, -half_track, wheel_radius),
                ('right_wheel_front', half_wheelbase, half_track, wheel_radius),
                ('left_wheel_back', -half_wheelbase, -half_track, wheel_radius),
                ('right_wheel_back', -half_wheelbase, half_track, wheel_radius),
            ]

            for frame_id, x_offset, y_offset, z_offset in wheel_frames:
                wheel_transform = geometry_msgs.msg.TransformStamped()
                wheel_transform.header.stamp = self.get_clock().now().to_msg()
                wheel_transform.header.frame_id = 'base_link'
                wheel_transform.child_frame_id = frame_id
                wheel_transform.transform.translation.x = x_offset
                wheel_transform.transform.translation.y = y_offset
                wheel_transform.transform.translation.z = z_offset
                wheel_transform.transform.rotation.x = 0.0
                wheel_transform.transform.rotation.y = 0.0
                wheel_transform.transform.rotation.z = 0.0
                wheel_transform.transform.rotation.w = 1.0
                self.br.sendTransform(wheel_transform)

            # Publish base_link to DepthCam_1
            depth_cam_transform = geometry_msgs.msg.TransformStamped()
            depth_cam_transform.header.stamp = self.get_clock().now().to_msg()
            depth_cam_transform.header.frame_id = 'base_link'
            depth_cam_transform.child_frame_id = 'DepthCam_1'
            depth_cam_transform.transform.translation.x = 0.55  # Positioned ahead of the robot center
            depth_cam_transform.transform.translation.y = 0.0  # Centered
            depth_cam_transform.transform.translation.z = 0.35  # Mid-height
            depth_cam_transform.transform.rotation.x = 0.0
            depth_cam_transform.transform.rotation.y = 0.0
            depth_cam_transform.transform.rotation.z = 0.0
            depth_cam_transform.transform.rotation.w = 1.0
            self.br.sendTransform(depth_cam_transform)

            # Publish base_link to laser_frame
            laser_transform = geometry_msgs.msg.TransformStamped()
            laser_transform.header.stamp = self.get_clock().now().to_msg()
            laser_transform.header.frame_id = 'base_link'
            laser_transform.child_frame_id = 'laser_frame'
            laser_transform.transform.translation.x = 0.5  # Slightly in front of the robot center
            laser_transform.transform.translation.y = 0.0  # Centered
            laser_transform.transform.translation.z = 0.40  # Slightly above ground
            laser_transform.transform.rotation.x = 0.0
            laser_transform.transform.rotation.y = 0.0
            laser_transform.transform.rotation.z = 0.0
            laser_transform.transform.rotation.w = 1.0
            self.br.sendTransform(laser_transform)


def main(args=None):
    rclpy.init(args=args)
    node = TransformBroadcaster()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()

