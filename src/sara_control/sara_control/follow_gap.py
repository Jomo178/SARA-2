# https://github.com/f1tenth/f1tenth_lab4_template

import rclpy 
from rclpy.node import Node
from sensor_msgs.msg import LaserScan
from rclpy.qos import qos_profile_sensor_data
from ackermann_msgs.msg import AckermannDrive
import numpy as np
import math

class FollowGap(Node):
    def __init__(self):
        super().__init__('follow_gap')

        self.car_width = 1.85
        self.safety_margin = 0.175
        self.stop_distance = 2.0
        self.max_steering = 0.35

        self.lidar_subscription = self.create_subscription(LaserScan, '/vehicle/lidar', self.lidar_callback, qos_profile_sensor_data)
        self.__ackermann_publisher = self.create_publisher(AckermannDrive, 'cmd_ackermann', 1)
        

    def lidar_callback(self, msg:LaserScan):
        ranges = np.array(msg.ranges, float)

        angles = msg.angle_min + np.arange(ranges.size) * msg.angle_increment

        stop = self.emergency_stop(ranges, angles)
        
        if(stop): return

        for deg in [-60, -30, 0, 30, 60]:
            target = np.deg2rad(deg)
            idx = np.argmin(np.abs(angles - target))

            self.get_logger().info(
                f"Angle {deg:+}°: {ranges[idx]:.2f} m"
            )
 
        ranges[np.abs(angles) > math.pi / 2] = 0.0

        process_ranges = self.process_lidar(ranges, msg.range_min, msg.range_max, msg.angle_increment)

        best_goal = self.find_max_gap(process_ranges, angles)

        if best_goal is None:
            stop_msg = AckermannDrive()
            stop_msg.speed = 0.0
            stop_msg.steering_angle = 0.0

            self.__ackermann_publisher.publish(stop_msg)
            return

        goal_angle = msg.angle_min + best_goal * msg.angle_increment

        kp = 0.5

        steering_angle = -float(max(-self.max_steering, min(self.max_steering, kp * goal_angle)))

        ackermann = AckermannDrive()
        ackermann.steering_angle = steering_angle
        ackermann.speed = self.calculate_speed(ranges[best_goal], steering_angle)

        self.get_logger().info(
    f"Best index: {best_goal}, "
    f"Goal angle: {np.degrees(goal_angle):.2f}°, "
    f"Scan range: {np.degrees(msg.angle_min):.1f}° "
    f"to {np.degrees(msg.angle_max):.1f}°"
    f"Steering: {steering_angle:.3f} rad, "
    f"Speed command: {ackermann.speed:.2f}"
)
        
        self.__ackermann_publisher.publish(ackermann)
    
    def find_max_gap(self, clean_lidar, angles):
        current = 0
        solution = 0
        final_s_pos = 0
        s_pos = None
        e_pos = 0

        for idx, value in enumerate(clean_lidar):
            if value != 0.0:
                if s_pos is None:
                    s_pos = idx
                current += 1
            else:
                s_pos = None
                current = 0

            if solution < current:
                solution = current
                final_s_pos = s_pos
                e_pos = idx

        if solution == 0:
            return None

        self.get_logger().info(
    f"Longest gap: {solution} measurements, "
    f"from index {final_s_pos} to {e_pos}"
)

        longest_gap = clean_lidar[final_s_pos:e_pos+1]
        gap_angles = angles[final_s_pos:e_pos + 1]

        weight_distance = 0.8 
        weight_angle = 0.25  
        weight_edge = 0.4 

        planning_distance = 10.0

        normalized_distance = (
            np.minimum(longest_gap, planning_distance) / planning_distance
        )

        indices = np.arange(final_s_pos, e_pos + 1)

        edge = np.minimum(indices - final_s_pos, e_pos - indices)

        max_edge = np.max(edge)
        if max_edge > 0:
            edge = edge / max_edge

        score = (weight_distance * normalized_distance) - (weight_angle * (np.abs(gap_angles) / (math.pi / 2))) + weight_edge * edge

        return int(final_s_pos + np.argmax(score))

    def process_lidar(self, scan, range_min, range_max, angle_increment):

        ranges = np.array(scan, dtype=float)

        valid = (
            np.isfinite(ranges)
            & (ranges >= range_min)
            & (ranges <= range_max)
        )

        candidates = np.where(valid, ranges, np.inf)

        ranges = np.nan_to_num(
            ranges,
            nan=0.0,
            posinf=range_max,
            neginf=0.0
        )

        ranges[ranges < range_min] = 0.0
        ranges[ranges > range_max] = range_max

        if not np.any(valid):
            return ranges

        obstacle_indices = np.flatnonzero(valid)

        clearance = self.car_width / 2 + self.safety_margin

        inflated = ranges.copy()

        for idx in obstacle_indices:
            distance = candidates[idx]

            half_angle = math.atan2(clearance, distance)
            bubble_radius = math.ceil(half_angle / abs(angle_increment))

            start = max(0, idx - bubble_radius)
            end = min(ranges.size, idx + bubble_radius + 1)

            inflated[start:end] = 0.0

        self.get_logger().info(
    f"Available directions: {np.count_nonzero(inflated)} / {inflated.size}"
)   
        

        return inflated

    def calculate_speed(self, distance, steering_angle):
        max_speed = 6.0
        full_speed_distance = 10.0
        max_steering = 0.35

        distance = np.nan_to_num(distance, nan=0.0, posinf=full_speed_distance, neginf=0.0)

        distance_factor = np.clip((distance - self.stop_distance) / (full_speed_distance - self.stop_distance), 0.0, 1.0)

        speed =  max_speed * distance_factor

        steering_factor = 1 - 0.5 * np.clip(abs(steering_angle) / max_steering, 0.0, 1.0)

        speed *= steering_factor

        return float(speed)

    def emergency_stop(self, ranges, angles):
        front_mask = np.abs(angles) <= np.deg2rad(15)

        front_ranges = ranges[front_mask]

        finite_ranges = front_ranges[np.isfinite(front_ranges)]

        if finite_ranges.size > 0:
            self.get_logger().info(
                f"Closest obstacle ahead: {np.min(finite_ranges):.2f} m"
            )
        else:
            self.get_logger().info("No finite LiDAR returns ahead")


        x = ranges * np.cos(angles)
        y = ranges * np.sin(angles)

        valid = np.isfinite(ranges)

        danger = np.any(
            valid
            & (x >= 0)
            & (x <= self.stop_distance)
            & (np.abs(y) <= self.car_width / 2 + self.safety_margin)
        )
        if danger:
            emergency_stop = AckermannDrive()
            emergency_stop.speed = 0.0

            self.__ackermann_publisher.publish(emergency_stop)
            self.get_logger().info("Emergency Stop!")
            return True

        return False


def main(args=None):
    rclpy.init(args=args)
    follow_gap = FollowGap()
    rclpy.spin(follow_gap)

    follow_gap.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()