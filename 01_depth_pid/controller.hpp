#pragma once

class DepthController {
public:
  double update(double target, double depth, double dt) {
    // TODO 推力の指令を N で返す。下向きが正
    (void)target; (void)depth; (void)dt;
    return 0.0;
  }
};
