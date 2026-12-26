class TopicMonitor:
    def __init__(self, period: float, timeout: float, max_latency: float):
        # TODO
        pass

    def on_message(self, sent: float, received: float) -> None:
        # TODO メッセージが届くたびに呼ばれる。時刻の単位は秒
        pass

    def status(self, now: float) -> str:
        # TODO NO_DATA、STALE、LATE、GAP、OK のどれかを返す
        raise NotImplementedError
