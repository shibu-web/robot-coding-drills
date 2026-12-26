#pragma once
#include <algorithm>
#include <optional>

class DepthController {
public:
  double update(double target, double depth, double dt) {
    const double error = target - depth;
    const double rate = prev_depth_ ? (depth - *prev_depth_) / dt : 0.0;
    prev_depth_ = depth;
    const double candidate = integral_ + error * dt;
    const double raw = kKp * error + kKi * candidate - kKd * rate;
    const double u = std::clamp(raw, -kLimit, kLimit);
    if (u == raw) integral_ = candidate;  // 上限に張り付いている間は積分を進めない
    return u;
  }

private:
  static constexpr double kKp = 20.0, kKi = 1.5, kKd = 45.0, kLimit = 40.0;
  double integral_ = 0.0;
  std::optional<double> prev_depth_;
};
