"""Tkinter slider GUI: publishes JointTrajectory on /arm_controller/joint_trajectory."""
import tkinter as tk
import rclpy
import math
from rclpy.node import Node
from trajectory_msgs.msg import JointTrajectory, JointTrajectoryPoint
from std_msgs.msg import String
from builtin_interfaces.msg import Duration

JOINTS = ['joint1', 'joint2', 'joint3', 'joint4']
LIM = 1.5708


def main():
    rclpy.init()
    node = Node('slider_gui')
    pub = node.create_publisher(JointTrajectory, '/arm_controller/joint_trajectory', 10)
    pub2 = node.create_publisher(String, 'arduinodegrees', 10)

    root = tk.Tk()
    root.title('Arm sliders (rad)')
    vars_ = []


    def send(_=None):
        values = [float(v.get()) for v in vars_]
        msg = JointTrajectory()
        msg2 = String()
        msg.joint_names = JOINTS
        pt = JointTrajectoryPoint()
        pt.positions = [float(v.get()) for v in vars_]
        pt.time_from_start = Duration(sec=0, nanosec=300_000_000)
        msg2.data = ','.join(f'{math.degrees(v) + 90:.0f}' for v in values)   # "90,135,45,90"
        msg.points.append(pt)
        pub.publish(msg)
        pub2.publish(msg2)

    for j in JOINTS:
        v = tk.DoubleVar(value=0.0)
        vars_.append(v)
        tk.Scale(root, label=j, from_=-LIM, to=LIM, resolution=0.01, orient='horizontal',
                 length=360, variable=v, command=send).pack(padx=10, pady=2)
    tk.Button(root, text='Reset', command=lambda: ([v.set(0.0) for v in vars_], send())).pack(pady=6)

    def spin():
        rclpy.spin_once(node, timeout_sec=0)
        root.after(20, spin)

    spin()
    try:
        root.mainloop()
    finally:
        node.destroy_node()
        rclpy.try_shutdown()
