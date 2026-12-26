# 問題2 途切れと遅れの見張り

制限時間35分。検索は自由。生成AIは使わない。

センサーのトピックが、決まった周期で届いているかを見張る部品を書く。前半は ROS なしで解ける。

## 前半 判定の部分

`monitor.py` の `TopicMonitor` を埋める。

- `on_message(sent, received)` は、メッセージが届くたびに呼ばれる。時刻の単位は秒
- `status(now)` は、今の状態を文字列で返す。重い順に見て、当てはまった最初のものを返す
    1. まだ1件も届いていない。`NO_DATA`
    2. 最後に届いてから `timeout` を超えた。`STALE`
    3. 直近の1件が、送ってから届くまでに `max_latency` を超えた。`LATE`
    4. 直近2件の届いた間隔が、`period` の1.5倍を超えた。`GAP`
    5. どれでもない。`OK`

確かめ方は `python3 test_monitor.py`

## 後半 ROS 2 のノードにする

`monitor_node.py` を自分で作る。

- `/sensor/header` を購読する。型は `std_msgs/msg/Header`。送信側は best effort で、10 Hz
- 0.2 秒ごとに `/sensor/status` へ `std_msgs/msg/String` で状態を出す
- 状態が変わったときだけログを1行出す

送信側は `python3 fake_sensor.py`。ときどき止まり、ときどき遅れる。

## 話す練習

- 見張りのノード自身が遅れたら、判定はどうなるか
- 送る側と受ける側が別の計算機なら、`LATE` の判定に何が必要か
