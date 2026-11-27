import rclpy
from rclpy.node import Node

from sensor_msgs.msg import LaserScan


class TTC(Node):
    def __init__(self):
        super().__init__('ttc_node')

        self.scan = self.create_subscription(LaserScan, '/scan', self.lidar_callback, 10)

    def lidar_callback(self, msg: LaserScan):
        self.get_logger().info(str(msg.ranges[0]))
        pass


def main(args=None):
    rclpy.init(args=args)

    ttc = TTC()
    rclpy.spin(ttc)
    ttc.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()