import rclpy
from rclpy.node import Node
from nav_msgs.msg import Odometry
import math
from geometry_msgs.msg import Quaternion

class OdometryPublisher(Node):
    def __init__(self):
        super().__init__('odom_publisher')
        
        # Publisher for odom data
        self.odom_pub = self.create_publisher(Odometry, '/odom', 10)
        
        # Create a timer to publish messages at 10Hz (0.1 second intervals)
        self.timer = self.create_timer(0.1, self.timer_callback)

        # Initialize robot's odometry state
        self.x = 0.0
        self.y = 0.0
        self.theta = 0.0  # robot's orientation in radians

        # Set the robot's linear velocity in the x-direction
        self.linear_velocity = 0.2  # meters per second
        self.angular_velocity = 0.0  # no angular motion for a straight line

    def timer_callback(self):
        # Simulate odometry (for the sake of the example, we are simply updating position)
        dt = 0.1  # Time step in seconds
        self.x += self.linear_velocity * dt * math.cos(self.theta)
        self.y += self.linear_velocity * dt * math.sin(self.theta)
        self.theta += self.angular_velocity * dt

        # Convert theta (yaw) to quaternion
        quat = self.euler_to_quaternion(0.0, 0.0, self.theta)

        # Create Odometry message
        odom = Odometry()
        odom.header.stamp = self.get_clock().now().to_msg()
        odom.header.frame_id = 'odom'
        odom.child_frame_id = 'base_link'

        # Set position
        odom.pose.pose.position.x = self.x
        odom.pose.pose.position.y = self.y
        odom.pose.pose.position.z = 0.0
        odom.pose.pose.orientation = quat

        # Set velocity (not used for movement in this example)
        odom.twist.twist.linear.x = self.linear_velocity
        odom.twist.twist.angular.z = self.angular_velocity

        # Publish the odometry message
        self.odom_pub.publish(odom)
        self.get_logger().info(f"Odometry published: x={self.x}, y={self.y}, theta={self.theta}")
        
    def euler_to_quaternion(self, roll, pitch, yaw):
        """Convert Euler angles to a quaternion."""
        q = Quaternion()
        cy = math.cos(yaw * 0.5)
        sy = math.sin(yaw * 0.5)
        cp = math.cos(pitch * 0.5)
        sp = math.sin(pitch * 0.5)
        cr = math.cos(roll * 0.5)
        sr = math.sin(roll * 0.5)

        q.w = cr * cp * cy + sr * sp * sy
        q.x = sr * cp * cy - cr * sp * sy
        q.y = cr * sp * cy + sr * cp * sy
        q.z = cr * cp * sy - sr * sp * cy

        return q

def main(args=None):
    rclpy.init(args=args)

    odom_publisher = OdometryPublisher()

    # Keep the node running indefinitely until manually stopped (Ctrl+C)
    rclpy.spin(odom_publisher)

    # Shutdown after the loop
    odom_publisher.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
