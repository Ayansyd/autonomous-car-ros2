import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist
import zenoh
import json
import socket

class ROS2ZenohBridge(Node):
    def __init__(self, target_ip, target_port):
        super().__init__('ros2_zenoh_bridge')
        
        # Initialize Zenoh
        self.config = zenoh.Config()
        self.zenoh_session = zenoh.open(self.config)
        self.zenoh_key = 'myros/velocity/cmd_vel'

        # Create ROS 2 subscriber
        self.subscription = self.create_subscription(
            Twist,
            'cmd_vel',  # ROS 2 topic name
            self.cmd_vel_callback,
            10
        )
        self.get_logger().info('ROS2-Zenoh bridge initialized, relaying /cmd_vel to Zenoh and Ethernet...')

        # Initialize UDP socket
        self.target_ip = target_ip
        self.target_port = target_port
        self.udp_socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)

    def cmd_vel_callback(self, msg):
        # Serialize the Twist message to JSON
        cmd_vel_data = {
            'linear': {
                'x': msg.linear.x,
                'y': msg.linear.y,
                'z': msg.linear.z
            },
            'angular': {
                'x': msg.angular.x,
                'y': msg.angular.y,
                'z': msg.angular.z
            }
        }
        cmd_vel_json = json.dumps(cmd_vel_data)
        
        # Publish to Zenoh
        self.zenoh_session.put(self.zenoh_key, cmd_vel_json)
        self.get_logger().info(f'Relayed cmd_vel to Zenoh: {cmd_vel_json}')

        # Send data over Ethernet (UDP)
        self.send_over_ethernet(cmd_vel_json)

    def send_over_ethernet(self, data):
        try:
            # Send the JSON data as bytes over UDP
            self.udp_socket.sendto(data.encode('utf-8'), (self.target_ip, self.target_port))
            self.get_logger().info(f'Sent cmd_vel over Ethernet to {self.target_ip}:{self.target_port}')
        except Exception as e:
            self.get_logger().error(f'Failed to send data over Ethernet: {e}')

    def destroy_node(self):
        # Clean up Zenoh session and close the UDP socket
        self.zenoh_session.close()
        self.udp_socket.close()
        super().destroy_node()

def main(args=None):
    rclpy.init(args=args)
    
    # Define the target IP and port for Ethernet communication
    target_ip = '10.0.0.10'  # Replace with the actual target IP address
    target_port = 5005            # Replace with the actual target port

    bridge_node = ROS2ZenohBridge(target_ip, target_port)
    try:
        rclpy.spin(bridge_node)
    except KeyboardInterrupt:
        bridge_node.get_logger().info("ROS2-Zenoh bridge shutting down...")
    finally:
        bridge_node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
