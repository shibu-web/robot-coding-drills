class TopicMonitor:
    def __init__(self, period, timeout, max_latency):
        self.period = period
        self.timeout = timeout
        self.max_latency = max_latency
        self.last = None      # 直近に届いた時刻
        self.interval = None  # 直近2件の間隔
        self.latency = 0.0

    def on_message(self, sent, received):
        if self.last is not None:
            self.interval = received - self.last
        self.last = received
        self.latency = received - sent

    def status(self, now):
        if self.last is None:
            return "NO_DATA"
        if now - self.last > self.timeout:
            return "STALE"
        if self.latency > self.max_latency:
            return "LATE"
        if self.interval is not None and self.interval > self.period * 1.5:
            return "GAP"
        return "OK"
