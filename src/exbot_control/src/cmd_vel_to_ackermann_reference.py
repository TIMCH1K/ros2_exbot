#!/usr/bin/env python3

import rclpy
from geometry_msgs.msg import Twist, TwistStamped
from rclpy.node import Node
from rclpy.qos import QoSProfile, ReliabilityPolicy


class CmdVelToAckermannReference(Node):
    def __init__(self) -> None:
        super().__init__("cmd_vel_to_ackermann_reference")

        self.declare_parameter("cmd_vel_topic", "/cmd_vel")
        self.declare_parameter("output_topic", "/ackermann_controller/reference")
        self.declare_parameter("frame_id", "base_link")

        cmd_vel_topic = self.get_parameter("cmd_vel_topic").value
        output_topic = self.get_parameter("output_topic").value
        self.frame_id = self.get_parameter("frame_id").value

        qos = QoSProfile(depth=10)
        qos.reliability = ReliabilityPolicy.RELIABLE

        self.sub = self.create_subscription(Twist, cmd_vel_topic, self.on_cmd_vel, qos)
        self.pub = self.create_publisher(TwistStamped, output_topic, qos)

    def on_cmd_vel(self, msg: Twist) -> None:
        out = TwistStamped()
        out.header.stamp = self.get_clock().now().to_msg()
        out.header.frame_id = self.frame_id
        out.twist = msg
        self.pub.publish(out)


def main() -> None:
    rclpy.init()
    node = CmdVelToAckermannReference()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()


if __name__ == "__main__":
    main()

