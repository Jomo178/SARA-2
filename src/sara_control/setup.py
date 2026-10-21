from setuptools import find_packages, setup
import os
from glob import glob

package_name = 'sara_control'

setup(
    name=package_name,
    version='0.0.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        (os.path.join('share', package_name, 'launch'), glob('launch/*'))
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='root',
    maintainer_email='root@todo.todo',
    description='TODO: Package description',
    license='Apache-2.0',
    extras_require={
        'test': [
            'pytest',
        ],
    },
    entry_points={
        'console_scripts': [
            'manual_control = sara_control.manual_control:main',
            'obstacle_avoider = sara_control.obstacle_avoider:main',
            'odometry = sara_control.odometry:main',
            'tf2_node = sara_control.tf2:main',
            'follow_gap = sara_control.follow_gap:main'
        ],
    },
)
