# 手を動かすときに使うコマンド

ROS 2 を調べる節の行と、`ros2 pkg executables`、`ros2 bag record`、`ros2 bag info` は、Humble で動かして確かめた。そのほかの ROS 2 の行には、動かして確かめていないものがある。書き出しの型は CHEATSHEET.md にある。

## 離れた環境にブラウザでつなぐ

```
ssh -L 6080:localhost:6080 ユーザー名@接続先
```

離れた計算機で動く画面を、手元のブラウザで開くときの形。番号と接続先は、その環境の案内に合わせる。つないだ端末は閉じない。手元のブラウザで `localhost:番号` を開く。

## 最初の3分で環境を知る

```
pwd                          # 今いる場所
ls -la                       # 何が置いてあるか
tree -L 2                    # フォルダの形。なければ ls -R
cat README.md                # 説明があれば読む
printenv ROS_DISTRO          # ROS 2 の版。空なら読み込まれていない
python3 --version
which codium code vim nano   # 使えるエディタ
```

ROS 2 が読み込まれていないときは `source /opt/ros/版の名前/setup.bash`。

## ファイルを探す、読む

```
grep -rn "depth" .           # 文字列をフォルダの中から探す
grep -rn "create_subscription" --include="*.py" .
find . -name "*.py"          # 名前で探す
less ファイル                 # 読む。q で終了、/文字 で検索
head -30 ファイル
tail -f ログ                  # 増えていくログを見続ける
```

## エディタ

```
codium --no-sandbox .        # 開かないときはこの指定を付ける
nano ファイル                 # Control+O で保存、Control+X で終了
vim ファイル                  # i で入力、Esc で戻る、:wq で保存して終了、:q! で捨てて終了
```

## Python を動かす

```
python3 node.py
python3 -m py_compile node.py        # 動かさずに文法だけ確かめる
python3 test_x.py                    # unittest のファイル
python3 -m pytest -q                 # pytest があれば
python3 -m pytest -q -k 名前の一部    # 1つだけ動かす
```

途中の値は `print(f"{x=}")` で見る。ノードの中なら `self.get_logger().info(f"{x=}")`。

## ROS 2 を調べる

動かないときは上から順に見る。つながり、速さ、中身の順。

```
ros2 node list                         # ノードは起動しているか
ros2 node info /ノード名                # そのノードが何を出し、何を受けているか
ros2 topic list -t                     # トピックの名前と型
ros2 topic info -v /topic              # 送信側と受信側、QoS は合っているか
ros2 topic hz /topic                   # 周期
ros2 topic echo /topic                 # 中身
ros2 topic echo --once /topic          # 1件だけ
ros2 topic echo --once --field stamp.sec /topic   # 項目を1つだけ
ros2 interface show std_msgs/msg/Header           # 型の中身
```

`echo` で何も出ないのに `hz` も出ないなら、QoS を疑う。送信側が best effort のときは `--qos-reliability best_effort` を付ける。

## ROS 2 を動かす、試しに送る

```
ros2 run パッケージ名 実行名
ros2 launch パッケージ名 ファイル.launch.py
ros2 pkg executables パッケージ名        # そのパッケージで動かせるもの
ros2 topic pub --once /in std_msgs/msg/Float32 "{data: 1.0}"
ros2 topic pub -r 10 /in std_msgs/msg/Float32 "{data: 1.0}"    # 10 Hz で送り続ける
ros2 param list
ros2 param get /ノード名 名前
ros2 param set /ノード名 名前 値
ros2 service list -t
ros2 service call /名前 型 "{}"
rqt_graph                              # つながりを図で見る
```

`topic pub --once` は、受ける側がいないと待ち続ける。受ける側を先に起動する。

## ビルド パッケージになっている場合

```
cd ワークスペース                       # src がある場所
colcon build --packages-select パッケージ名
colcon build --symlink-install         # Python を書き換えるたびにビルドしなくて済む
source install/setup.bash              # ビルドのあと、端末ごとに必ず
```

動かない原因の多くは、ビルド後の `source` 忘れ。Python のノードを足したのに見つからないときは、`setup.py` の `entry_points` に書いたかを見る。

## 記録を取る、再生する

```
ros2 bag record -o 名前 /topic
ros2 bag info 名前
ros2 bag play 名前
```

## 端末の操作

```
Control+C                    # 止める
Control+R                    # 前に打ったコマンドを探す
Tab                          # 補完。ros2 のトピック名も補完される
Control+Shift+C / V          # 端末の中で写す、貼る
ps aux | grep python         # 動いているものを探す
kill 番号                     # 自分が動かしたものを止める
```

## 変更を確かめる git が使える場合

```
git status
git diff                     # 何を変えたか。振り返りで見せられる
git log --oneline -5
```

## 症状から引く

- ノードは動いているのに、何も届かない
    - 名前が違う。`ros2 topic list -t` で綴りと先頭の `/` を見る
    - QoS が合わない。`ros2 topic info -v`
- `ros2` が見つからない、パッケージが見つからない
    - `source` していない
- 周期が遅い
    - コールバックの中で止まっている。`sleep`、重い計算、ファイルの書き込み
- 値がおかしい
    - 単位、符号、角度のまたぎ、1件目が届く前
- 直したのに変わらない
    - 保存していない。ビルドし直していない。古いノードが動いたまま
