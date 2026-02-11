# import the header packages first like rclpy 

# make a class to control the bot 


# create the publisher to the topic /cmd_vel whihc is used to publish the velocities 

# now use the pid to move the bot 10 meters in the gazebo 

# import rclpy
# import time


#!/usr/bin/env python3

import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist
from nav_msgs.msg import Odometry
import math


class MoveDistancePID(Node):

    def __init__(self):
        super().__init__('move_distance_pid')

        # Publisher
        self.cmd_pub = self.create_publisher(Twist, '/cmd_vel', 10)

        # Subscriber (odometry feedback)
        self.odom_sub = self.create_subscription(
            Odometry,
            '/odom',
            self.odom_callback,
            10
        )

        # PID parameters
        self.kp = 0.8
        self.ki = 0.01
        self.kd = 0.2

        # PID variables
        self.error_sum = 0.0
        self.last_error = 0.0

        # Target distance (20 meters)
        self.target_distance = 20.0

        # Position tracking
        self.start_x = None
        self.start_y = None
        self.current_distance = 0.0

        # Timer for control loop (10 Hz)
        self.timer = self.create_timer(0.1, self.control_loop)

    def odom_callback(self, msg):

        x = msg.pose.pose.position.x
        y = msg.pose.pose.position.y

        # Store initial position
        if self.start_x is None:
            self.start_x = x
            self.start_y = y

        # Calculate traveled distance
        dx = x - self.start_x
        dy = y - self.start_y

        self.current_distance = math.sqrt(dx**2 + dy**2)

    def control_loop(self):

        # Calculate error
        error = self.target_distance - self.current_distance

        # Stop condition
        if error <= 0.05:  # 5 cm tolerance
            self.get_logger().info("Target reached! Stopping robot.")
            self.stop_robot()
            rclpy.shutdown()
            return

        # PID calculations
        self.error_sum += error
        derivative = error - self.last_error

        velocity = (
            self.kp * error +
            self.ki * self.error_sum +
            self.kd * derivative
        )

        # Limit velocity (safety)
        velocity = max(min(velocity, 0.8), -0.8)

        self.last_error = error

        # Publish velocity
        twist = Twist()
        twist.linear.x = velocity
        twist.angular.z = 0.0

        self.cmd_pub.publish(twist)

        self.get_logger().info(
            f"Distance: {self.current_distance:.2f} m | Error: {error:.2f}"
        )

    def stop_robot(self):
        twist = Twist()
        self.cmd_pub.publish(twist)


def main(args=None):
    rclpy.init(args=args)
    node = MoveDistancePID()
    rclpy.spin(node)


if __name__ == '__main__':
    main()


