import rclpy
from rclpy.node import Node
import tf2_ros
import geometry_msgs.msg
from tf2_ros import TransformBroadcaster

class StaticMapOdomTFPublisher(Node):
    def __init__(self):
        super().__init__('static_map_odom_tf_publisher')
        self.tf_broadcaster = TransformBroadcaster(self)
        self.timer = self.create_timer(0.1, self.publish_transform)  # Publish every 0.1s
        

    def publish_transform(self):
        transform = geometry_msgs.msg.TransformStamped()

        # Set the header information
        transform.header.stamp = self.get_clock().now().to_msg()
        transform.header.frame_id = 'map'  # Parent frame
        transform.child_frame_id = 'odom'  # Child frame

        # Set translation (example values, replace with your actual values)
        transform.transform.translation.x = self.position.x
        transform.transform.translation.y = self.position.y
        transform.transform.translation.z = self.position.z

        # Set rotation (example values, replace with your actual rotation)
        transform.transform.rotation.x = self.orientation.x
        transform.transform.rotation.y = self.orientation.y
        transform.transform.rotation.z = self.orientation.z
        transform.transform.rotation.w = 1.0

        # Publish the transform (this will remain static)
        self.tf_broadcaster.sendTransform(transform)

def main(args=None):
    rclpy.init(args=args)
    node = StaticMapOdomTFPublisher()
    rclpy.spin(node)

    # Shutdown ROS2
    rclpy.shutdown()

if __name__ == '__main__':
    main()
