from setuptools import find_packages, setup

package_name = 'proctoring_system'

setup(
    name=package_name,
    version='0.0.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='eslamnawar',
    maintainer_email='eslamnawar@todo.todo',
    description='TODO: Package description',
    license='TODO: License declaration',
    extras_require={
        'test': [
            'pytest',
        ],
    },
    entry_points={
        'console_scripts': [
             'camera_node = proctoring_system.camera_node:main',
            'face_node = proctoring_system.face_node:main',
            'object_node = proctoring_system.object_node:main',
            'depth_node = proctoring_system.depth_node:main',
            'behavior_node = proctoring_system.behavior_node:main',
            'rule_node = proctoring_system.rule_node:main',
            'alert_node = proctoring_system.alert_node:main',
            'monitor_node = proctoring_system.monitor_node:main',
        ],
    },
)
