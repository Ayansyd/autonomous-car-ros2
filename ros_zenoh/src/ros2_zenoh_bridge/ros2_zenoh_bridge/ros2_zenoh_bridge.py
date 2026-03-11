import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist
import zenoh
import json
import socket
import struct

class ROS2ZenohBridge(Node):
    def __init__(self):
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
        self.get_logger().info('ROS2-Zenoh bridge initialized, relaying /cmd_vel to Zenoh...')
 
        # Set up socket for sending data over Ethernet
        self.destination_ip = '192.168.1.14'  # Replace with actual IP of the destination device
        self.destination_port = 1000            # Replace with the actual port number
        
        # Create a UDP socket and bind it to the local interface with SO_REUSEADDR and SO_REUSEPORT options
        self.sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        
        # Set the SO_REUSEADDR and SO_REUSEPORT options to allow reusing the socket address and port
        self.sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)  # Allow reuse of address
        self.sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEPORT, 1)  # Allow reuse of port
        
        # Bind to your local IP address and a specific port
        try:
            self.sock.bind(('192.168.1.11', 1024))  # Local IP and port for binding
            self.get_logger().info("Socket successfully bound to 192.168.1.11:1024")
        except OSError as e:
            self.get_logger().error(f"Error binding socket: {e}")
            return

    def cmd_vel_callback(self, msg):
        # Serialize the Twist message to JSON with .4f precision
        cmd_vel_data = {
            'x': format(msg.linear.x, '.4f'),
            'z': format(msg.angular.z, '.4f')
        }
        cmd_vel_json = json.dumps(cmd_vel_data)
        # Publish to Zenoh
        self.zenoh_session.put(self.zenoh_key, cmd_vel_json)
        self.get_logger().info(f'Relayed cmd_vel to Zenoh: {cmd_vel_json}')
 
        # Send data over Ethernet frame
        self.send_data_over_ethernet(cmd_vel_json)
 
    def send_data_over_ethernet(self, data):
        try:
            eth_frame = self.create_ethernet_frame(data)
            self.sock.sendto(eth_frame, (self.destination_ip, self.destination_port))
            self.get_logger().info(f'Sent data over Ethernet: {data}')
        except socket.error as e:
            self.get_logger().error(f'Error sending data over Ethernet: {e}')
 
    def create_ethernet_frame(self, payload):
        # Create a simple Ethernet frame with a dummy header (for demonstration)
        dest_mac = bytes.fromhex('665544332211')  # Destination MAC address without colons
        src_mac = bytes.fromhex('48b02df772d9')    # Your source MAC address without colons
 
        ethertype = struct.pack('!H', 0x0800)  # IPv4 Ethertype
        # Create Ethernet frame (6 bytes dest MAC + 6 bytes src MAC + 2 bytes ethertype + payload)
        return dest_mac + src_mac + ethertype + payload.encode()
 
    def destroy_node(self):
        # Clean up Zenoh session and socket
        self.zenoh_session.close()
        self.sock.close()
        super().destroy_node()

def main(args=None):
    rclpy.init(args=args)
    bridge_node = ROS2ZenohBridge()
    try:
        rclpy.spin(bridge_node)
    except KeyboardInterrupt:
        bridge_node.get_logger().info("ROS2-Zenoh bridge shutting down...")
    finally:
        bridge_node.destroy_node()
        rclpy.shutdown()
 
if __name__ == '__main__':
    main()

