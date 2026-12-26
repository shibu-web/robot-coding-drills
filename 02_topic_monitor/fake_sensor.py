"""10 Hz で Header を出す。100 件ごとに 1 秒止まり、37 件ごとに時刻を 0.1 秒古くする。"""
import rclpy
from rclpy.duration import Duration
from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data
from std_msgs.msg import Header


class FakeSensor(Node):
    def __init__(self):
        super().__init__("fake_sensor")
        self.pub = self.create_publisher(Header, "/sensor/header", qos_profile_sensor_data)
        self.count = 0
        self.create_timer(0.1, self.tick)

    def tick(self):
        self.count += 1
        if self.count % 100 >= 90:
            return
        stamp = self.get_clock().now()
        if self.count % 37 == 0:
            stamp = stamp - Duration(seconds=0.1)
        self.pub.publish(Header(stamp=stamp.to_msg(), frame_id="sensor"))


def main():
    rclpy.init()
    try:
        rclpy.spin(FakeSensor())
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
