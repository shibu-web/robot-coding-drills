import rclpy
from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data
from std_msgs.msg import Float32


class Plant(Node):
    def __init__(self):
        super().__init__("plant")
        self.z = self.v = self.f = 0.0
        self.pub = self.create_publisher(Float32, "/depth", qos_profile_sensor_data)
        self.create_subscription(Float32, "/thrust", self.on_thrust, 10)
        self.create_timer(0.05, self.tick)

    def on_thrust(self, msg):
        self.f = max(-40.0, min(40.0, msg.data))

    def tick(self):
        self.v += (self.f - 5.0 - 20.0 * self.v * abs(self.v)) / 30.0 * 0.05
        self.z += self.v * 0.05
        if self.z < 0.0:
            self.z = self.v = 0.0
        self.pub.publish(Float32(data=self.z))


def main():
    rclpy.init()
    try:
        rclpy.spin(Plant())
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
