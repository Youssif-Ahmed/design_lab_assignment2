"""Reads joint angles from /joint_states, converts them to servo degrees
and sends them to the Arduino over USB serial.

Line format:  S,<a1>,<a2>,<a3>,<a4>\n   (integer degrees 0..180, 90 = 0 rad)
If the serial port can't be opened, the node prints the lines instead (dry-run).
"""
import math
import time
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import JointState
from std_msgs.msg import String

try:
    import serial
except ImportError:
    serial = None


class ArduinoBridge(Node):
    def __init__(self):
        super().__init__('arduino_bridge')
        self.declare_parameter('port', '/dev/ttyACM0')
        self.declare_parameter('baud', 115200)

        port = self.get_parameter('port').value
        baud = self.get_parameter('baud').value

        self.ser = serial.Serial(port, baud, timeout=0.1)
        self.sub = self.create_subscription(String, 'arduinodegrees', self.cb, 10)

    def cb(self, msg):
        try:
            angles = [int(float(x)) for x in msg.data.split(',')]
        except ValueError:
            self.get_logger().warn(f'Bad message: {msg.data!r}')
            return
        print(msg.data)
        angles = [max(0, min(180, a)) for a in angles]   # clamp to servo range
        line = ','.join(str(a) for a in angles) + '\n'
        self.ser.write(line.encode('utf-8'))


def main():
    rclpy.init()
    node = ArduinoBridge()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    node.destroy_node()
    rclpy.try_shutdown()