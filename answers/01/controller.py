class DepthController:
    KP, KI, KD, LIMIT = 20.0, 1.5, 45.0, 40.0

    def __init__(self):
        self.integral = 0.0
        self.prev_depth = None

    def update(self, target, depth, dt):
        error = target - depth
        # 微分は誤差ではなく深さに掛ける。目標が急に変わっても指令が跳ねない
        rate = 0.0 if self.prev_depth is None else (depth - self.prev_depth) / dt
        self.prev_depth = depth
        candidate = self.integral + error * dt
        raw = self.KP * error + self.KI * candidate - self.KD * rate
        u = max(-self.LIMIT, min(self.LIMIT, raw))
        # 上限に張り付いている間は積分を進めない
        if u == raw:
            self.integral = candidate
        return u
