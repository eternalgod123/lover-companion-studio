#!/usr/bin/env python3
# Copyright (c) 2026 eternalgod123. All rights reserved.
# NON-COMMERCIAL · 仅供学习、交流、参考与娱乐，禁止任何商业使用。
# Demo only，按「现状」提供，风险自负，作者不承担任何法律责任。详见 LICENSE / DISCLAIMER.md。

"""相处状态与时间轴（陪伴版 LS1）。

用法：
  python3 state.py init --since 2026-12-16 --vars '{"closeness":60,"trust":60,"secure":60,"cling":40,"distance":20}'
  python3 state.py show
  python3 state.py apply --var closeness --delta 1 --reason "分享日常"
  python3 state.py decay --days 3
  python3 state.py set --var distance --value 10 --reason "用户手动调整"
  python3 state.py timeline --limit 10
  python3 state.py reset

只依赖标准库。状态写在技能目录 references/state.json。
数值只用于陪伴语气，不要对用户报分数。
"""

import argparse
import datetime as dt
import json
import pathlib
import sys

VARS = ["closeness", "trust", "secure", "cling", "distance", "favor"]
DEFAULT = {"closeness": 60, "trust": 60, "secure": 60, "cling": 40, "distance": 20, "favor": 50}
LABEL = {"closeness": "亲密", "trust": "信任", "secure": "安全感", "cling": "黏人", "distance": "距离感", "favor": "好感度"}
ROOT = pathlib.Path(__file__).resolve().parent.parent
PATH = ROOT / "references" / "state.json"
DAILY_CAP = 5
DECAY_CAP = 7


def today():
    return dt.date.today().isoformat()


def load():
    if not PATH.exists():
        return None
    return json.loads(PATH.read_text(encoding="utf-8"))


def save(st):
    PATH.parent.mkdir(parents=True, exist_ok=True)
    PATH.write_text(json.dumps(st, ensure_ascii=False, indent=2), encoding="utf-8")


def clip(v):
    return max(0, min(100, int(v)))


def used_today(st, var, day):
    return sum(abs(e["delta"]) for e in st["timeline"]
               if e["date"] == day and e["var"] == var and not e.get("manual"))


def _round(x):
    """四舍五入（half-up），不用银行家舍入，保证确定性。"""
    import math
    return int(math.floor(x + 0.5)) if x >= 0 else -int(math.floor(-x + 0.5))


def favor_gain(st, delta):
    """好感度总闸门：只缩放其余五个变量，好感度自身不被缩放。

    正向增量 × (1/2 + F/100)，负向增量 × (3/2 - F/100)。
    F=50 时两个系数都是 1，完全等同旧行为。
    """
    f = st["vars"].get("favor", 50)
    return _round(delta * (0.5 + f / 100)) if delta > 0 else _round(delta * (1.5 - f / 100))


def change(st, var, delta, reason, day=None, manual=False):
    day = day or today()
    delta = int(delta)
    if var != "favor" and not manual and delta:
        delta = favor_gain(st, delta)
    if not manual:
        room = max(0, DAILY_CAP - used_today(st, var, day))
        if abs(delta) > room:
            delta = room if delta > 0 else -room
    old = st["vars"][var]
    new = clip(old + delta)
    real = new - old
    if real == 0 and not manual:
        return None
    st["vars"][var] = new
    entry = {"date": day, "var": var, "label": LABEL[var], "delta": real,
             "from": old, "to": new, "reason": reason}
    if manual:
        entry["manual"] = True
    st["timeline"].append(entry)
    return entry


def main():
    ap = argparse.ArgumentParser(description="相处状态与时间轴")
    ap.add_argument("cmd", choices=["init", "show", "apply", "decay", "set", "timeline", "reset"])
    ap.add_argument("--since")
    ap.add_argument("--vars")
    ap.add_argument("--var")
    ap.add_argument("--delta", type=int, default=0)
    ap.add_argument("--value", type=int)
    ap.add_argument("--reason", default="")
    ap.add_argument("--date")
    ap.add_argument("--days", type=int, default=1)
    ap.add_argument("--limit", type=int, default=20)
    args = ap.parse_args()

    if args.cmd == "init":
        st = {"format": "LS1", "since": args.since or today(), "autoEvolve": True,
              "vars": dict(DEFAULT), "timeline": []}
        if args.vars:
            for k, v in json.loads(args.vars).items():
                if k in VARS:
                    st["vars"][k] = clip(v)
        save(st)
        print(json.dumps(st, ensure_ascii=False, indent=2))
        return 0

    if args.cmd == "reset":
        if PATH.exists():
            PATH.unlink()
        print("已清除本机状态文件")
        return 0

    st = load()
    if st is None:
        print("还没有状态，先 init", file=sys.stderr)
        return 1

    if args.cmd == "show":
        print(json.dumps(st, ensure_ascii=False, indent=2))
        return 0

    if args.cmd == "timeline":
        for e in st["timeline"][-args.limit:]:
            print(f'{e["date"]} {e["label"]} {e["delta"]:+d} → {e["to"]}（{e["reason"]}）')
        return 0

    if args.cmd == "apply":
        if args.var not in VARS:
            print("未知变量", file=sys.stderr)
            return 1
        e = change(st, args.var, args.delta, args.reason, day=args.date)
        save(st)
        print(json.dumps(e or {"info": "已到边界或今日封顶"}, ensure_ascii=False))
        return 0

    if args.cmd == "set":
        if args.var not in VARS or args.value is None:
            print("需要 --var 与 --value", file=sys.stderr)
            return 1
        e = change(st, args.var, clip(args.value) - st["vars"][args.var],
                   args.reason or "手动调整", day=args.date, manual=True)
        save(st)
        print(json.dumps(e, ensure_ascii=False))
        return 0

    if args.cmd == "decay":
        days = max(1, min(args.days, DECAY_CAP))
        out = []
        for var, delta in (("closeness", -days), ("cling", -days), ("distance", days), ("favor", -days)):
            e = change(st, var, delta, f"{days} 天未聊的自然回落", manual=True)
            if e:
                out.append(e)
        save(st)
        print(json.dumps(out, ensure_ascii=False, indent=2))
        return 0
    return 0


if __name__ == "__main__":
    sys.exit(main())
