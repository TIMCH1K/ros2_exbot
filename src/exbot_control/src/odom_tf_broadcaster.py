#!/usr/bin/env python3

import math
from typing import Optional

import rclpy
from geometry_msgs.msg import TransformStamped
from nav_msgs.msg import Odometry
from rclpy.node import Node
from rclpy.qos import QoSProfile, ReliabilityPolicy
from rclpy.time import Time
from tf2_ros import TransformBroadcaster


class OdomTfBroadcaster(Node):
    def __init__(self) -> None:
        super().__init__("odom_tf_broadcaster")

        self.declare_parameter("odom_topic", "/ackermann_controller/odometry")
        self.declare_parameter("publish_odom_topic", "/odom")
        self.declare_parameter("odom_frame_id", "odom")
        self.declare_parameter("base_frame_id", "base_link")
        self.declare_parameter("use_child_frame_id", True)
        self.declare_parameter("publish_rate_hz", 30.0)

        self.odom_topic = self.get_parameter("odom_topic").value
        self.publish_odom_topic = self.get_parameter("publish_odom_topic").value
        self.odom_frame_id_param = self.get_parameter("odom_frame_id").value
        self.base_frame_id_param = self.get_parameter("base_frame_id").value
        self.use_child_frame_id = self.get_parameter("use_child_frame_id").value
        publish_rate_hz = float(self.get_parameter("publish_rate_hz").value)

        qos = QoSProfile(depth=50)
        qos.reliability = ReliabilityPolicy.RELIABLE

        self.sub = self.create_subscription(Odometry, self.odom_topic, self.on_odom, qos)
        self.odom_pub = self.create_publisher(Odometry, self.publish_odom_topic, 10)
        self.broadcaster = TransformBroadcaster(self)

        self.last_tf = TransformStamped()
        self.last_tf.header.frame_id = self.odom_frame_id_param
        self.last_tf.child_frame_id = self.base_frame_id_param
        self.last_tf.transform.translation.x = 0.0
        self.last_tf.transform.translation.y = 0.0
        self.last_tf.transform.translation.z = 0.0
        self.last_tf.transform.rotation.x = 0.0
        self.last_tf.transform.rotation.y = 0.0
        self.last_tf.transform.rotation.z = 0.0
        self.last_tf.transform.rotation.w = 1.0

        self.last_sent_stamp: Optional[Time] = None

        period = 1.0 / max(1e-3, publish_rate_hz)
        self.timer = self.create_timer(period, self.publish_last_tf)

    @staticmethod
    def _finite(v: float) -> bool:
        return math.isfinite(v)

    def on_odom(self, msg: Odometry) -> None:
        odom_frame_id = msg.header.frame_id if msg.header.frame_id else self.odom_frame_id_param
        child_frame_id: str
        if self.use_child_frame_id and msg.child_frame_id:
            child_frame_id = msg.child_frame_id
        else:
            child_frame_id = self.base_frame_id_param

        stamp = Time.from_msg(msg.header.stamp)
        now = self.get_clock().now()
        if stamp.nanoseconds == 0:
            stamp = now

        self.last_sent_stamp = stamp

        odom_out = Odometry()
        odom_out.header.stamp = stamp.to_msg()
        odom_out.header.frame_id = odom_frame_id
        odom_out.child_frame_id = child_frame_id
        odom_out.pose = msg.pose
        odom_out.twist = msg.twist
        self.odom_pub.publish(odom_out)

        p = msg.pose.pose.position
        q = msg.pose.pose.orientation

        ok = (
            self._finite(p.x) and self._finite(p.y) and self._finite(p.z)
            and self._finite(q.x) and self._finite(q.y) and self._finite(q.z) and self._finite(q.w)
        )

        if ok:
            tf = TransformStamped()
            tf.header.stamp = stamp.to_msg()
            tf.header.frame_id = odom_frame_id
            tf.child_frame_id = child_frame_id
            tf.transform.translation.x = p.x
            tf.transform.translation.y = p.y
            tf.transform.translation.z = p.z
            tf.transform.rotation = q
            self.last_tf = tf
            self.broadcaster.sendTransform(self.last_tf)
        else:
            self.last_tf.header.frame_id = odom_frame_id
            self.last_tf.child_frame_id = child_frame_id
            self.last_tf.header.stamp = stamp.to_msg()

    def publish_last_tf(self) -> None:
        if self.last_sent_stamp is None:
            tf = TransformStamped()
            tf.header.frame_id = self.last_tf.header.frame_id
            tf.child_frame_id = self.last_tf.child_frame_id
            tf.transform = self.last_tf.transform
            tf.header.stamp = self.get_clock().now().to_msg()
            self.broadcaster.sendTransform(tf)
            return
        self.broadcaster.sendTransform(self.last_tf)


def main():
    rclpy.init()
    node = OdomTfBroadcaster()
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

