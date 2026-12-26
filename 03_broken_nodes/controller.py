import time

import rclpy
from rclpy.node import Node
from std_msgs.msg import Float32

TARGET = 5.0


class Controller(Node):
    def __init__(self):
        super().__init__("controller")
        self.depth = None
        self.prev = None
        self.integral = 0.0
        self.create_subscription(Float32, "/depth", self.on_depth, 10)
        self.pub = self.create_publisher(Float32, "/thrust", 10)
        self.create_timer(0.05, self.tick)

    def on_depth(self, msg):
        self.depth = msg.data

    def tick(self):
        if self.depth is None:
            return
        error = self.depth - TARGET
        rate = 0.0 if self.prev is None else (self.depth - self.prev) / 0.05
        self.prev = self.depth
        self.integral += error * 0.05
        u = 20.0 * error + 1.0 * self.integral - 45.0 * rate
        self.pub.publish(Float32(data=max(-40.0, min(40.0, u))))
        self.save_log(u)

    def save_log(self, u):
        time.sleep(0.3)  # 記録装置への書き込みの代わり
        self.get_logger().info(f"depth={self.depth:.2f} u={u:.1f}")


def main():
    rclpy.init()
    try:
        rclpy.spin(Controller())
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
