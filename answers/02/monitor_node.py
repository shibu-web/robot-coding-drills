import rclpy
from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data
from rclpy.time import Time
from std_msgs.msg import Header, String
from monitor import TopicMonitor


class MonitorNode(Node):
    def __init__(self):
        super().__init__("monitor")
        self.monitor = TopicMonitor(period=0.1, timeout=0.5, max_latency=0.05)
        self.prev = None
        # 送信側が best effort なので、受ける側も合わせる
        self.create_subscription(Header, "/sensor/header", self.on_header, qos_profile_sensor_data)
        self.pub = self.create_publisher(String, "/sensor/status", 10)
        self.create_timer(0.2, self.on_timer)

    def now(self):
        return self.get_clock().now().nanoseconds * 1e-9

    def on_header(self, msg):
        self.monitor.on_message(Time.from_msg(msg.stamp).nanoseconds * 1e-9, self.now())

    def on_timer(self):
        status = self.monitor.status(self.now())
        self.pub.publish(String(data=status))
        if status != self.prev:
            self.get_logger().info(f"{self.prev} -> {status}")
            self.prev = status


def main():
    rclpy.init()
    try:
        rclpy.spin(MonitorNode())
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
