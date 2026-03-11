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
        # For now, we'll just log the number of scan points received
        self.get_logger().info(f"Received {len(msg.ranges)} lidar scan points")

    def publish_transforms(self):
        if self.position is not None and self.orientation is not None:
            # Create a TransformStamped message for map -> odom (dynamic transform)
            map_to_odom = geometry_msgs.msg.TransformStamped()
            map_to_odom.header.stamp = self.get_clock().now().to_msg()
            map_to_odom.header.frame_id = 'map'
            map_to_odom.child_frame_id = 'odom'
            map_to_odom.transform.translation.x = self.position.x
            map_to_odom.transform.translation.y = self.position.y
            map_to_odom.transform.translation.z = self.position.z
            map_to_odom.transform.rotation = self.orientation

            # Publish map -> odom transform (dynamic, updating as robot moves)
            self.br.sendTransform(map_to_odom)

            # Create a TransformStamped message for odom -> base_link (dynamic transform)
            odom_to_base_link = geometry_msgs.msg.TransformStamped()
            odom_to_base_link.header.stamp = self.get_clock().now().to_msg()
            odom_to_base_link.header.frame_id = 'odom'
            odom_to_base_link.child_frame_id = 'base_link'
            odom_to_base_link.transform.translation.x = self.position.x  #0.0
            odom_to_base_link.transform.translation.y = self.position.y  #0.0
            odom_to_base_link.transform.translation.z = self.position.z  #0.0
            odom_to_base_link.transform.rotation = self.orientation

            # Publish odom -> base_link transform (dynamic, updating as robot moves)
            self.br.sendTransform(odom_to_base_link)

            # Publish base_link to wheel frames (static, fixed relationship)
            wheel_frames = [
                ('left_wheel_front', 3.281761, -2.112563, 1.204635),
                ('left_wheel_back', -3.38075, -1.722563, 1.204625),
                ('right_wheel_back', -3.38075, 1.722438, 1.204625),
                ('right_wheel_front', 3.281761, 2.112438, 1.204635)
            ]

            for frame_id, x_offset, y_offset, z_offset in wheel_frames:
                wheel_transform = geometry_msgs.msg.TransformStamped()
                wheel_transform.header.stamp = self.get_clock().now().to_msg()
                wheel_transform.header.frame_id = 'base_link'
                wheel_transform.child_frame_id = frame_id
                wheel_transform.transform.translation.x = x_offset
                wheel_transform.transform.translation.y = y_offset
                wheel_transform.transform.translation.z = z_offset
                wheel_transform.transform.rotation.x = 0.0  # Default rotation (aligned with base_link)
                wheel_transform.transform.rotation.y = 0.0
                wheel_transform.transform.rotation.z = 0.0
                wheel_transform.transform.rotation.w = 1.0

                # Publish each wheel transform (static, fixed relationship)
                self.br.sendTransform(wheel_transform)

            # Publish base_link to DepthCam_1 (static, fixed relationship)
            depth_cam_transform = geometry_msgs.msg.TransformStamped()
            depth_cam_transform.header.stamp = self.get_clock().now().to_msg()
            depth_cam_transform.header.frame_id = 'base_link'
            depth_cam_transform.child_frame_id = 'DepthCam_1'
            depth_cam_transform.transform.translation.x = 0.95623
            depth_cam_transform.transform.translation.y = -6.3e-05
            depth_cam_transform.transform.translation.z = 3.823376
            depth_cam_transform.transform.rotation.x = 0.0
            depth_cam_transform.transform.rotation.y = 0.0
            depth_cam_transform.transform.rotation.z = 0.0
            depth_cam_transform.transform.rotation.w = 1.0
            self.br.sendTransform(depth_cam_transform)

            # Publish base_link to laser_frame (static, fixed relationship)
            laser_transform = geometry_msgs.msg.TransformStamped()
            laser_transform.header.stamp = self.get_clock().now().to_msg()
            laser_transform.header.frame_id = 'base_link'
            laser_transform.child_frame_id = 'laser_frame'
            laser_transform.transform.translation.x = 0.0    #3.030521
            laser_transform.transform.translation.y = 0.0    #-6.3e-05
            laser_transform.transform.translation.z = 0.0   #3.823376
            laser_transform.transform.rotation.x = 0.0
            laser_transform.transform.rotation.y = 0.0
            laser_transform.transform.rotation.z = 0.0
            laser_transform.transform.rotation.w = 1.0

            # Publish laser_frame transform (static, fixed relationship)
            self.br.sendTransform(laser_transform)


def main(args=None):
    rclpy.init(args=args)
    node = TransformBroadcaster()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()
