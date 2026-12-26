# 書き出しの型とコマンド

## Python のノード

```python
import rclpy
from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data
from std_msgs.msg import Float32

class MyNode(Node):
    def __init__(self):
        super().__init__("my_node")
        self.latest = None
        self.create_subscription(Float32, "/in", self.on_msg, qos_profile_sensor_data)
        self.pub = self.create_publisher(Float32, "/out", 10)
        self.create_timer(0.05, self.on_timer)

    def on_msg(self, msg):
        self.latest = msg.data          # 受けたら持っておくだけ

    def on_timer(self):
        if self.latest is None:
            return
        self.pub.publish(Float32(data=self.latest))

def main():
    rclpy.init()
    rclpy.spin(MyNode())

if __name__ == "__main__":
    main()
```

## C++ のノード

```cpp
#include <chrono>
#include <memory>
#include <optional>
#include "rclcpp/rclcpp.hpp"
#include "std_msgs/msg/float32.hpp"
using namespace std::chrono_literals;
using std_msgs::msg::Float32;

class MyNode : public rclcpp::Node {
public:
  MyNode() : Node("my_node") {
    sub_ = create_subscription<Float32>("/in", rclcpp::SensorDataQoS(),
      [this](Float32::ConstSharedPtr msg) { latest_ = msg->data; });
    pub_ = create_publisher<Float32>("/out", 10);
    timer_ = create_wall_timer(50ms, [this] {
      if (!latest_) return;
      Float32 out;
      out.data = *latest_;
      pub_->publish(out);
    });
  }
private:
  std::optional<float> latest_;
  rclcpp::Subscription<Float32>::SharedPtr sub_;
  rclcpp::Publisher<Float32>::SharedPtr pub_;
  rclcpp::TimerBase::SharedPtr timer_;
};

int main(int argc, char ** argv) {
  rclcpp::init(argc, argv);
  rclcpp::spin(std::make_shared<MyNode>());
  rclcpp::shutdown();
}
```

## C++ のパッケージ

```
mkdir -p ~/ws/src && cd ~/ws/src
ros2 pkg create my_pkg --build-type ament_cmake --dependencies rclcpp std_msgs
```

`CMakeLists.txt` に足す3つ。

```cmake
add_executable(my_node src/my_node.cpp)
ament_target_dependencies(my_node rclcpp std_msgs)
install(TARGETS my_node DESTINATION lib/${PROJECT_NAME})
```

```
cd ~/ws && colcon build --packages-select my_pkg
source install/setup.bash
ros2 run my_pkg my_node
```

## 調べるコマンド

| 知りたいこと | コマンド |
| --- | --- |
| 何が動いているか | `ros2 node list`、`ros2 topic list -t` |
| 誰が出して誰が受けているか、QoS は合っているか | `ros2 topic info -v /depth` |
| 周期 | `ros2 topic hz /depth` |
| 中身 | `ros2 topic echo /depth` |
| 手で1件送る | `ros2 topic pub --once /in std_msgs/msg/Float32 "{data: 1.0}"` |
| 型の中身 | `ros2 interface show std_msgs/msg/Header` |

## 動かないときに見る順

1. ノードが起動しているか。`source` を忘れていないか
2. トピックの名前と型が両側で同じか
3. QoS。送る側が best effort で受ける側が reliable だと届かない
4. 周期。コールバックの中で長く止まっていないか
5. 値。単位、符号、座標の向き
