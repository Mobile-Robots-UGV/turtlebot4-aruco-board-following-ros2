from launch import LaunchDescription
from launch_ros.actions import Node
from ament_index_python.packages import get_package_share_directory
import os


def generate_launch_description():
    config_file = os.path.join(
        get_package_share_directory('board_follower_ros'),
        'config',
        'board_follower.yaml'
    )

    return LaunchDescription([
        Node(
            package='board_follower_ros',
            executable='board_follower_node',
            name='board_follower_node',
            output='screen',
            parameters=[config_file],
        )
    ])