# 問題3の答え

不具合は3つ。1つ直すと次が見える順に並んでいる。

1. QoS が合っていない。`/depth` の送信側は best effort、受ける側は既定の reliable。つながらないので `depth` が None のままで、`/thrust` が1件も出ない
    - 見つけ方。`ros2 topic hz /depth` は動くのに、`/thrust` が出ない。`ros2 topic info -v /depth` で両側の Reliability を比べる。起動時に、QoS が合わないという警告も出る
    - 直し方。購読の最後の引数を `qos_profile_sensor_data` にする
2. 符号が逆。`error = self.depth - TARGET` だと、浅いときに浮く向きの推力が出る
    - 見つけ方。`ros2 topic echo /thrust` が −40 に張り付き、`/depth` が 0 のまま
    - 直し方。`error = TARGET - self.depth`
3. タイマーの中で 0.3 秒止まっている。実行器は1本の流れで順に処理するので、止まっている間は深さの受信も進まない。20 Hz のはずが 3 Hz ほどになる
    - 見つけ方。`ros2 topic hz /thrust`
    - 直し方。この課題では `save_log` の待ちを外すか、20回に1回だけ記録する。本当に遅い書き込みが必要なら、キューに積んで別のスレッドで書く

残る弱点。上限に張り付いている間も積分が進み、行きすぎが大きくなる。周期を 0.05 と決め打ちしているので、実際の間隔とずれると微分と積分が狂う。自分から言えるとよい。
