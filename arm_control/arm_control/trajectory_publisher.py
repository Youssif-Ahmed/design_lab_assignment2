"""Cycles the arm through a few poses by publishing JointTrajectory messages."""
import rclpy
from rclpy.node import Node
from trajectory_msgs.msg import JointTrajectory, JointTrajectoryPoint
from builtin_interfaces.msg import Duration
from std_msgs.msg import String
import math

JOINTS = ['joint1', 'joint2', 'joint3', 'joint4']
POSES = [
    [0.0, 0.0, 0.0, 0.0],
    [1.0, 0.5, -0.5, 0.3],
    [-1.0, -0.5, 0.8, -0.3],
    [0.0, 0.8, 0.8, 0.8],
]


class TrajectoryPublisher(Node):
    def __init__(self):
        super().__init__('trajectory_publisher')
        self.pub = self.create_publisher(JointTrajectory, '/arm_controller/joint_trajectory', 10)
        self.pub2 = self.create_publisher(String, 'arduinodegrees', 10)
        self.i = 0
        self.create_timer(4.0, self.step)

    def step(self):
        msg = JointTrajectory()
        msg2 = String()
        msg.joint_names = JOINTS
        pt = JointTrajectoryPoint()
        pt.positions = POSES[self.i % len(POSES)]
        pt.time_from_start = Duration(sec=2, nanosec=0)
        msg2.data = ','.join(f'{math.degrees(v) + 90:.0f}' for v in (POSES[self.i % len(POSES)]))
        msg.points.append(pt)
        self.pub.publish(msg)
        self.pub2.publish(msg2)
        self.get_logger().info(f'Published pose {self.i % len(POSES)}: {pt.positions}')
        self.i += 1


def main():
    rclpy.init()
    node = TrajectoryPublisher()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    node.destroy_node()
    rclpy.try_shutdown()
