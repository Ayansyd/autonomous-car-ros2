from setuptools import setup
import os
from glob import glob

package_name = 'ros2_zenoh_bridge'

setup(
    name=package_name,
    version='0.0.0',
    packages=[package_name],
    data_files=[
        (os.path.join('share', package_name), ['package.xml']),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='your_name',
    maintainer_email='your_email@example.com',
    description='ROS 2 to Zenoh bridge for cmd_vel topic',
    license='Apache License 2.0',
    tests_require=['pytest'],
    entry_points={
        'console_scripts': [
            'ros2_zenoh_bridge = ros2_zenoh_bridge.ros2_zenoh_bridge:main',
            'zenoh_eth = ros2_zenoh_bridge.zenoh_eth:main',
        ],
    },
)
