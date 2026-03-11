from setuptools import find_packages, setup
import os

package_name = 'jetson_pkg'

setup(
    name=package_name,
    version='0.0.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        # Add resource index for the package
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        
        # Include the package.xml file
        ('share/' + package_name, ['package.xml']),

        # Include the launch directory
        ('share/' + package_name + '/launch', 
            [os.path.join('launch', f) for f in os.listdir('launch')]),

        # Include the maps directory
        ('share/' + package_name + '/config',
             [os.path.join('config', f) for f in os.listdir('config')]),

    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='orinnano256',
    maintainer_email='mohammedayansyed02@gmail.com',
    description='TODO: Package description',
    license='TODO: License declaration',
    tests_require=['pytest'],
    entry_points={
        'console_scripts': [
            'odom_publisher = jetson_pkg.odom_publisher:main',
            'tf_try = jetson_pkg.tf_try:main',
            'cmd_to_odom = jetson_pkg.cmd_to_odom:main',
        ],
    },
)
