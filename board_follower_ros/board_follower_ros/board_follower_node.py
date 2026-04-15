#!/usr/bin/env python3

from __future__ import annotations

import rclpy
from rclpy.node import Node
from geometry_msgs.msg import PoseStamped, TwistStamped


class BoardFollowerNode(Node):
    def __init__(self) -> None:
        super().__init__("board_follower_node")

        self.declare_parameter("pose_topic", "/robot_09/board_pose")
        self.declare_parameter("cmd_vel_topic", "/robot_09/cmd_vel")
        self.declare_parameter("target_distance", 0.65)
        self.declare_parameter("k_linear", 0.8)
        self.declare_parameter("k_angular", 2.0)
        self.declare_parameter("max_linear_speed", 0.15)
        self.declare_parameter("max_angular_speed", 0.6)
        self.declare_parameter("x_deadband", 0.02)
        self.declare_parameter("z_deadband", 0.03)
        self.declare_parameter("lost_timeout", 0.5)
        self.declare_parameter("control_rate", 10.0)

        self.pose_topic = str(self.get_parameter("pose_topic").value)
        self.cmd_vel_topic = str(self.get_parameter("cmd_vel_topic").value)
        self.target_distance = float(self.get_parameter("target_distance").value)
        self.k_linear = float(self.get_parameter("k_linear").value)
        self.k_angular = float(self.get_parameter("k_angular").value)
        self.max_linear_speed = float(self.get_parameter("max_linear_speed").value)
        self.max_angular_speed = float(self.get_parameter("max_angular_speed").value)
        self.x_deadband = float(self.get_parameter("x_deadband").value)
        self.z_deadband = float(self.get_parameter("z_deadband").value)
        self.lost_timeout = float(self.get_parameter("lost_timeout").value)
        self.control_rate = float(self.get_parameter("control_rate").value)

        self.last_pose: PoseStamped | None = None
        self.last_pose_time = None

        self.pose_sub = self.create_subscription(
            PoseStamped,
            self.pose_topic,
            self.pose_callback,
            10,
        )

        self.cmd_pub = self.create_publisher(TwistStamped, self.cmd_vel_topic, 10)

        self.timer = self.create_timer(1.0 / self.control_rate, self.control_loop)

        self.get_logger().info(f"Subscribed to pose topic: {self.pose_topic}")
        self.get_logger().info(f"Publishing TwistStamped to: {self.cmd_vel_topic}")

    def pose_callback(self, msg: PoseStamped) -> None:
        self.last_pose = msg
        self.last_pose_time = self.get_clock().now()

    def clamp(self, value: float, low: float, high: float) -> float:
        return max(low, min(high, value))

    def make_twist(self, linear_x: float = 0.0, angular_z: float = 0.0) -> TwistStamped:
        msg = TwistStamped()
        msg.header.stamp = self.get_clock().now().to_msg()
        msg.twist.linear.x = float(linear_x)
        msg.twist.angular.z = float(angular_z)
        return msg

    def stop_robot(self) -> None:
        self.cmd_pub.publish(self.make_twist(0.0, 0.0))

    def control_loop(self) -> None:
        if self.last_pose is None or self.last_pose_time is None:
            self.stop_robot()
            return

        age = (self.get_clock().now() - self.last_pose_time).nanoseconds * 1e-9
        if age > self.lost_timeout:
            self.stop_robot()
            return

        x = float(self.last_pose.pose.position.x)
        z = float(self.last_pose.pose.position.z)

        # z controls forward/backward distance
        distance_error = z - self.target_distance

        # x controls centering in the image
        center_error = x

        if abs(distance_error) < self.z_deadband:
            distance_error = 0.0

        if abs(center_error) < self.x_deadband:
            center_error = 0.0

        linear_x = self.k_linear * distance_error
        angular_z = -self.k_angular * center_error

        linear_x = self.clamp(linear_x, -self.max_linear_speed, self.max_linear_speed)
        angular_z = self.clamp(angular_z, -self.max_angular_speed, self.max_angular_speed)

        self.cmd_pub.publish(self.make_twist(linear_x, angular_z))

        self.get_logger().info(
            f"x={x:.3f} z={z:.3f} "
            f"distance_error={distance_error:.3f} center_error={center_error:.3f} "
            f"cmd_linear={linear_x:.3f} cmd_angular={angular_z:.3f}"
        )


def main(args=None) -> None:
    rclpy.init(args=args)
    node = BoardFollowerNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.stop_robot()
        node.destroy_node()
        rclpy.shutdown()


if __name__ == "__main__":
    main()