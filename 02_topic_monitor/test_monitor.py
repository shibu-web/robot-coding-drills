import unittest
from monitor import TopicMonitor


class TestMonitor(unittest.TestCase):
    def setUp(self):
        self.m = TopicMonitor(period=0.1, timeout=0.5, max_latency=0.05)

    def test_no_data(self):
        self.assertEqual(self.m.status(10.0), "NO_DATA")

    def test_first_message_is_ok(self):
        self.m.on_message(1.00, 1.01)
        self.assertEqual(self.m.status(1.02), "OK")

    def test_regular(self):
        for k in range(5):
            self.m.on_message(1 + k * 0.1, 1.01 + k * 0.1)
        self.assertEqual(self.m.status(1.45), "OK")

    def test_gap_then_recover(self):
        self.m.on_message(1.00, 1.01)
        self.m.on_message(1.30, 1.31)
        self.assertEqual(self.m.status(1.32), "GAP")
        self.m.on_message(1.40, 1.41)
        self.assertEqual(self.m.status(1.42), "OK")

    def test_late_is_heavier_than_gap(self):
        self.m.on_message(1.00, 1.01)
        self.m.on_message(1.30, 1.40)
        self.assertEqual(self.m.status(1.41), "LATE")

    def test_stale_is_heavier_than_late(self):
        self.m.on_message(1.00, 1.20)
        self.assertEqual(self.m.status(2.00), "STALE")


if __name__ == "__main__":
    unittest.main()
