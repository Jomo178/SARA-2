import rclpy
from rclpy.node import Node
from tf2_ros import TransformBroadcaster, StaticTransformBroadcaster
from geometry_msgs.msg import TransformStamped
from nav_msgs.msg import Odometry as OdometryMsg

class TF2(Node):
    def __init__(self):
        super().__init__('tf2')

        self.static_broadcaster = StaticTransformBroadcaster(self)
        self.broadcaster = TransformBroadcaster(self)
        self.subscription = self.create_subscription(OdometryMsg, '/odom', self.odom_callback, 10)
        self.publish_lidar_transform()

    def publish_lidar_transform(self):
        static_tf = TransformStamped()
        static_tf.header.stamp = self.get_clock().now().to_msg()
        static_tf.header.frame_id = 'base_link'
        static_tf.child_frame_id = 'lidar'

        static_tf.transform.translation.x = 1.11
        static_tf.transform.translation.y = 0.0
        static_tf.transform.translation.z = 1.16

        static_tf.transform.rotation.x = 0.0
        static_tf.transform.rotation.y = 0.0
        static_tf.transform.rotation.z = 0.0
        static_tf.transform.rotation.w = 1.0

        self.static_broadcaster.sendTransform(static_tf)

    def odom_callback(self, msg: OdometryMsg):
        tf = TransformStamped()
        tf.header.stamp = msg.header.stamp
        tf.header.frame_id = msg.header.frame_id
        tf.child_frame_id = msg.child_frame_id

        tf.transform.translation.x = msg.pose.pose.position.x
        tf.transform.translation.y = msg.pose.pose.position.y
        tf.transform.translation.z = msg.pose.pose.position.z

        tf.transform.rotation.x = msg.pose.pose.orientation.x
        tf.transform.rotation.y = msg.pose.pose.orientation.y
        tf.transform.rotation.z = msg.pose.pose.orientation.z
        tf.transform.rotation.w = msg.pose.pose.orientation.w

        self.broadcaster.sendTransform(tf)

def main(args=None):
    rclpy.init(args=args)
    tf2 = TF2()
    rclpy.spin(tf2)

    tf2.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
