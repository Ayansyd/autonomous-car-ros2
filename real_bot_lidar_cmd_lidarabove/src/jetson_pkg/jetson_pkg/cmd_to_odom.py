#!/usr/bin/env python3

import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist
from nav_msgs.msg import Odometry
from geometry_msgs.msg import Quaternion
import math


class SimulatedOdom(Node):
    def __init__(self):
        super().__init__('simulated_odom')
        
        # Initialize parameters
        self.x = 0.0  # Robot's x position
        self.y = 0.0  # Robot's y position
        self.theta = 0.0  # Robot's orientation in radians

        self.last_time = self.get_clock().now()

        # Subscriptions and Publishers
        self.cmd_vel_subscriber = self.create_subscription(
            Twist,
            '/cmd_vel',
            self.cmd_vel_callback,
            10
        )
        self.odom_publisher = self.create_publisher(
            Odometry,
            '/odom',
            10
        )

        # Timer for publishing odom at 20 FPS (20 Hz)
        self.timer = self.create_timer(0.05, self.publish_odom)

        # Initialize twist message to store the last received velocity
        self.current_velocity = Twist()

    def cmd_vel_callback(self, msg):
        """Callback function for /cmd_vel subscription."""
        self.current_velocity = msg

    def euler_to_quaternion(self, roll, pitch, yaw):
        """
        Convert Euler angles to quaternion.
        """
        qx = math.sin(roll / 2) * math.cos(pitch / 2) * math.cos(yaw / 2) - math.cos(roll / 2) * math.sin(pitch / 2) * math.sin(yaw / 2)
        qy = math.cos(roll / 2) * math.sin(pitch / 2) * math.cos(yaw / 2) + math.sin(roll / 2) * math.cos(pitch / 2) * math.sin(yaw / 2)
        qz = math.cos(roll / 2) * math.cos(pitch / 2) * math.sin(yaw / 2) - math.sin(roll / 2) * math.sin(pitch / 2) * math.cos(yaw / 2)
        qw = math.cos(roll / 2) * math.cos(pitch / 2) * math.cos(yaw / 2) + math.sin(roll / 2) * math.sin(pitch / 2) * math.sin(yaw / 2)
        return qx, qy, qz, qw

    def publish_odom(self):
        """Generate and publish odometry data."""
        # Get the current time and calculate the time elapsed
        current_time = self.get_clock().now()
        dt = (current_time - self.last_time).nanoseconds * 1e-9  # Convert nanoseconds to seconds
        self.last_time = current_time

        # Update the robot's pose based on velocity and elapsed time
        linear_velocity = self.current_velocity.linear.x
        angular_velocity = self.current_velocity.angular.z

        self.x += linear_velocity * math.cos(self.theta) * dt
        self.y += linear_velocity * math.sin(self.theta) * dt
        self.theta += angular_velocity * dt

        # Normalize theta to the range [-pi, pi]
        self.theta = math.atan2(math.sin(self.theta), math.cos(self.theta))

        # Create quaternion for orientation
        qx, qy, qz, qw = self.euler_to_quaternion(0, 0, self.theta)
        orientation = Quaternion()
        orientation.x = qx
        orientation.y = qy
        orientation.z = qz
        orientation.w = qw

        # Fill the odometry message
        odom = Odometry()
        odom.header.stamp = current_time.to_msg()
        odom.header.frame_id = 'odom'
        odom.child_frame_id = 'base_link'

        # Set position
        odom.pose.pose.position.x = self.x
        odom.pose.pose.position.y = self.y
        odom.pose.pose.position.z = 0.0
        odom.pose.pose.orientation = orientation

        # Set velocity
        odom.twist.twist.linear.x = linear_velocity
        odom.twist.twist.linear.y = 0.0
        odom.twist.twist.angular.z = angular_velocity

        # Publish odometry
        self.odom_publisher.publish(odom)


def main(args=None):
    rclpy.init(args=args)
    node = SimulatedOdom()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
