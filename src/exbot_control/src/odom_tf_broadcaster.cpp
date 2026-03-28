#include <cmath>
#include <memory>
#include <string>

#include "geometry_msgs/msg/transform_stamped.hpp"
#include "nav_msgs/msg/odometry.hpp"
#include "rclcpp/rclcpp.hpp"
#include "tf2_ros/transform_broadcaster.h"

class OdomTfBroadcaster : public rclcpp::Node
{
public:
  OdomTfBroadcaster()
  : Node("odom_tf_broadcaster")
  {
    odom_topic_ = this->declare_parameter<std::string>("odom_topic", "/ackermann_controller/odometry");
    odom_frame_id_param_ = this->declare_parameter<std::string>("odom_frame_id", "odom");
    base_frame_id_param_ = this->declare_parameter<std::string>("base_frame_id", "base_link");
    publish_rate_hz_ = this->declare_parameter<double>("publish_rate_hz", 30.0);
    use_child_frame_id_ = this->declare_parameter<bool>("use_child_frame_id", true);

    sub_ = this->create_subscription<nav_msgs::msg::Odometry>(
      odom_topic_, rclcpp::SensorDataQoS(),
      std::bind(&OdomTfBroadcaster::on_odom, this, std::placeholders::_1));

    broadcaster_ = std::make_shared<tf2_ros::TransformBroadcaster>(this);

    // Initialize to a valid identity transform, so TF frames exist even before the first odom msg arrives.
    last_tf_.header.frame_id = odom_frame_id_param_;
    last_tf_.child_frame_id = base_frame_id_param_;
    last_tf_.transform.translation.x = 0.0;
    last_tf_.transform.translation.y = 0.0;
    last_tf_.transform.translation.z = 0.0;
    last_tf_.transform.rotation.x = 0.0;
    last_tf_.transform.rotation.y = 0.0;
    last_tf_.transform.rotation.z = 0.0;
    last_tf_.transform.rotation.w = 1.0;

    const auto period = std::chrono::duration<double>(1.0 / std::max(1e-3, publish_rate_hz_));
    timer_ = this->create_wall_timer(
      std::chrono::duration_cast<std::chrono::milliseconds>(period),
      std::bind(&OdomTfBroadcaster::publish_last_tf, this));
  }

private:
  static bool is_finite(double v) {return std::isfinite(v);}

  void on_odom(const nav_msgs::msg::Odometry::SharedPtr msg)
  {
    const auto & p = msg->pose.pose.position;
    const auto & q = msg->pose.pose.orientation;

    // Pick frame ids.
    const std::string odom_frame_id = !msg->header.frame_id.empty() ? msg->header.frame_id : odom_frame_id_param_;
    const std::string child_frame_id =
      (use_child_frame_id_ && !msg->child_frame_id.empty()) ? msg->child_frame_id : base_frame_id_param_;

    // Determine time to stamp.
    rclcpp::Time stamp = msg->header.stamp;
    if (stamp.nanoseconds() == 0) {
      stamp = this->now();
    }

    geometry_msgs::msg::TransformStamped tf;
    tf.header.stamp = stamp;
    tf.header.frame_id = odom_frame_id;
    tf.child_frame_id = child_frame_id;

    const bool ok =
      is_finite(p.x) && is_finite(p.y) && is_finite(p.z) &&
      is_finite(q.x) && is_finite(q.y) && is_finite(q.z) && is_finite(q.w);

    if (ok) {
      tf.transform.translation.x = p.x;
      tf.transform.translation.y = p.y;
      tf.transform.translation.z = p.z;
      tf.transform.rotation = q;
      last_tf_ = tf;
    } else {
      // Keep the previous valid transform, but update its stamp/frame ids.
      last_tf_.header.stamp = stamp;
      last_tf_.header.frame_id = odom_frame_id;
      last_tf_.child_frame_id = child_frame_id;
    }
  }

  void publish_last_tf()
  {
    // Keep updating stamp, so consumers that require recent timestamps keep working.
    last_tf_.header.stamp = this->now();
    broadcaster_->sendTransform(last_tf_);
  }

  std::string odom_topic_;
  std::string odom_frame_id_param_;
  std::string base_frame_id_param_;
  double publish_rate_hz_{30.0};
  bool use_child_frame_id_{true};

  rclcpp::Subscription<nav_msgs::msg::Odometry>::SharedPtr sub_;
  std::shared_ptr<tf2_ros::TransformBroadcaster> broadcaster_;
  rclcpp::TimerBase::SharedPtr timer_;

  geometry_msgs::msg::TransformStamped last_tf_;
};

int main(int argc, char ** argv)
{
  rclcpp::init(argc, argv);
  rclcpp::spin(std::make_shared<OdomTfBroadcaster>());
  rclcpp::shutdown();
  return 0;
}

