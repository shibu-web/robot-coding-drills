// 深さ方向だけの機体のシミュレーター。ここは書き換えない。
#include <algorithm>
#include <cmath>
#include <cstdio>
#include <deque>
#include "controller.hpp"

int main() {
  const double mass = 30, buoy = 5, drag = 20, limit = 40, dt = 0.05, target = 5;
  DepthController c;
  double z = 0, v = 0, peak = 0, worst = 0;
  bool over = false;
  std::deque<double> queue(4, 0.0);  // 0.2 秒の遅れ
  for (int k = 0; k < 1200; ++k) {
    const double t = k * dt;
    const double u = c.update(target, z, dt);
    over = over || std::abs(u) > limit + 1e-9;
    queue.push_back(std::clamp(u, -limit, limit));
    const double f = queue.front();
    queue.pop_front();
    v += (f - buoy - drag * v * std::abs(v)) / mass * dt;
    z += v * dt;
    if (z < 0) { z = 0; v = 0; }
    peak = std::max(peak, z);
    if (t >= 40) worst = std::max(worst, std::abs(target - z));
    if (k % 40 == 0) std::printf("t=%5.1f  depth=%6.3f  u=%7.2f\n", t, z, u);
  }
  const bool a = !over, b = peak - target <= 0.5, d = worst <= 0.1;
  std::printf("1 指令の範囲      %s\n", a ? "OK" : "NG");
  std::printf("2 行きすぎ %6.3f m %s\n", peak - target, b ? "OK" : "NG");
  std::printf("3 残った差 %6.3f m %s\n", worst, d ? "OK" : "NG");
  return a && b && d ? 0 : 1;
}
