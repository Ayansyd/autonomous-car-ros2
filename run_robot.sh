#!/bin/bash

# Function to check and change Jetson IP address
set_jetson_ip() {
    local eth_interface="eth0"
    local wifi_interface="wlan0"
    local desired_eth_ip="192.168.1.10"
    local desired_wifi_ip="192.168.1.20"

    echo "Checking Jetson IP configuration..."

    current_eth_ip=$(ip addr show $eth_interface | grep "inet " | awk '{print $2}' | cut -d'/' -f1)
    current_wifi_ip=$(ip addr show $wifi_interface | grep "inet " | awk '{print $2}' | cut -d'/' -f1)

    if [ "$current_eth_ip" != "$desired_eth_ip" ]; then
        echo "Setting Ethernet IP to $desired_eth_ip..."
        sudo ip addr flush dev $eth_interface
        sudo ip addr add $desired_eth_ip/24 dev $eth_interface
        sudo ip link set $eth_interface up
    else
        echo "Ethernet IP is already $desired_eth_ip"
    fi

    if [ "$current_wifi_ip" != "$desired_wifi_ip" ]; then
        echo "Setting WiFi IP to $desired_wifi_ip..."
        sudo ip addr flush dev $wifi_interface
        sudo ip addr add $desired_wifi_ip/24 dev $wifi_interface
        sudo ip link set $wifi_interface up
    else
        echo "WiFi IP is already $desired_wifi_ip"
    fi
}

# Ping S32G to check connectivity
check_connection() {
    local s32g_ip="192.168.1.100"
    echo "Pinging S32G at $s32g_ip..."
    if ping -c 3 $s32g_ip > /dev/null; then
        echo "S32G is reachable."
    else
        echo "S32G is not reachable. Please check the connection."
        exit 1
    fi
}

# Start ROS 2 Zenoh bridge in a new terminal
start_zenoh_bridge() {
    echo "Starting ROS 2 Zenoh Bridge..."
    gnome-terminal -- bash -c "cd /home/orin/Desktop/autonomous_car_control/ros_zenoh && source install/setup.bash && ros2 run ros2_zenoh_bridge ros2_zenoh_bridge; exec bash"
    echo "Zenoh Bridge started in a new terminal."
}

# Start mobile controller server in a new terminal
start_mobile_controller_server() {
    echo "Starting Mobile Controller Server..."
    gnome-terminal -- bash -c "cd && cd /home/orin/Desktop/autonomous_car_control/IAST_mobile_controller/IAST_mobile_controller/iast_ws/iast_ws && python3 iast_server.py; exec bash"
    echo "Mobile Controller Server started in a new terminal."
}

# Launch SLAM or autonomous navigation in a new terminal and set LiDAR permissions
start_navigation() {
    echo "Setting permissions for LiDAR device..."
    sudo chmod 666 /dev/ttyUSB0
    
    echo "Sourcing ydlidar_launch..."
    gnome-terminal -- bash -c "cd && cd /home/orin/Desktop/autonomous_car_control/real_bot_lidar_cmd_lidarabove/src/ydlidar_ros2_driver && source install/setup.bash && cd ../.. && source install/setup.bash && ros2 launch jetson_pkg nav2.launch.py; exec bash"
    echo "Navigation launched in a new terminal."
}

# Cleanup function to terminate processes
cleanup() {
    echo "Terminating all processes..."
    kill -TERM $zenoh_pid $controller_pid $navigation_pid
    echo "All processes terminated."
}

# Main execution
echo "Running robot startup script..."

# Step 1: Set Jetson IP addresses
#set_jetson_ip

# Step 2: Check connectivity to S32G
#check_connection

# Step 3: Start required services and processes
start_zenoh_bridge
start_mobile_controller_server
start_navigation

# Trap SIGINT (Ctrl+C) to clean up processes
trap cleanup SIGINT

# Wait for processes to finish (to keep the script running)
wait

