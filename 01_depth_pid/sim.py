"""深さ方向だけの機体のシミュレーター。ここは書き換えない。"""
import argparse
import random
from collections import deque
from controller import DepthController

MASS, BUOY, DRAG, LIMIT, DELAY, DT, T_END, TARGET = 30.0, 5.0, 20.0, 40.0, 0.2, 0.05, 60.0, 5.0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--noise", type=float, default=0.0, help="深さの計測に乗せるばらつき。m")
    ap.add_argument("--step", action="store_true", help="30 秒で目標を 2 m に変える")
    args = ap.parse_args()
    rng = random.Random(0)
    c = DepthController()
    z = v = 0.0
    queue = deque([0.0] * round(DELAY / DT))
    peak, worst, over = 0.0, 0.0, False
    for k in range(round(T_END / DT)):
        t = k * DT
        target = 2.0 if args.step and t >= 30.0 else TARGET
        u = float(c.update(target, z + rng.uniform(-args.noise, args.noise), DT))
        over |= abs(u) > LIMIT + 1e-9
        queue.append(max(-LIMIT, min(LIMIT, u)))
        f = queue.popleft()
        v += (f - BUOY - DRAG * v * abs(v)) / MASS * DT
        z += v * DT
        if z < 0.0:
            z, v = 0.0, 0.0
        if t < 30.0 or not args.step:
            peak = max(peak, z)
        if t >= (50.0 if args.step else 40.0):
            worst = max(worst, abs(target - z))
        if k % 40 == 0:
            print(f"t={t:5.1f}  depth={z:6.3f}  u={u:7.2f}")
    ok = [not over, peak - TARGET <= 0.5, worst <= 0.1]
    print(f"1 指令の範囲      {'OK' if ok[0] else 'NG'}")
    print(f"2 行きすぎ {peak - TARGET:6.3f} m {'OK' if ok[1] else 'NG'}")
    print(f"3 残った差 {worst:6.3f} m {'OK' if ok[2] else 'NG'}")
    if args.step:
        print("  目標を変えた回は、3 を 50 秒以降の 2 m との差で見ている")
    return 0 if all(ok) else 1


if __name__ == "__main__":
    raise SystemExit(main())
