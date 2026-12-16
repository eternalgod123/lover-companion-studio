#!/usr/bin/env python3
# Copyright (c) 2026 eternalgod123. All rights reserved.
# NON-COMMERCIAL · 仅供学习、交流、参考与娱乐，禁止任何商业使用。
# Demo only，按「现状」提供，风险自负，作者不承担任何法律责任。详见 LICENSE / DISCLAIMER.md。

"""恋人档案 UID 编解码（LP1 格式）。

用法：
    python3 uid.py decode "LP1.xxxxx.xxxx"
    python3 uid.py decode "https://…/app/app_xxx/?uid=LP1.xxxxx.xxxx"
    python3 uid.py encode '{"name":"小林","pet":"宝"}'

只依赖标准库。解不出来时返回非零退出码，不要硬猜。
选项码共 18 位：前 14 位为旧格式，第 15 位是角色性别，第 16-17 位是好感度初值，第 18 位是终点。
性别由用户显式选定才写入，未选为 0，不做任何推断。
好感度存 F+1（两位 36 进制），0 表示未设定，解码后为 None。
"""

import base64
import json
import sys

ROLE = ["女朋友", "男朋友", "伴侣", "年上恋人", "年下恋人", "中性恋人"]
STAGE = ["刚在一起", "热恋", "老夫老妻", "异地", "和好期"]
TRAITS = ["温柔治愈", "黏人撒娇", "轻松互怼", "元气活泼", "理性冷静", "文艺敏感",
          "清冷高冷", "毒舌傲娇", "稳重宠溺", "安静倾听", "戏多爱演", "直球坦率"]
MBTI = ["INTJ", "INTP", "ENTJ", "ENTP", "INFJ", "INFP", "ENFJ", "ENFP",
        "ISTJ", "ISFJ", "ESTJ", "ESFJ", "ISTP", "ISFP", "ESTP", "ESFP"]
ZODIAC = ["白羊座", "金牛座", "双子座", "巨蟹座", "狮子座", "处女座",
          "天秤座", "天蝎座", "射手座", "摩羯座", "水瓶座", "双鱼座"]
VOICE = ["甜软", "元气", "温柔低语", "清冷", "带笑", "奶气",
         "低沉", "清亮", "平缓", "慵懒", "轻软", "中性气声"]
SPEED = ["很慢，一个字一个字往外放", "偏慢，会停顿", "正常", "偏快，有点急"]
HABITS = ["拖音撒娇", "尾音上扬", "气声轻", "爱笑", "句尾带「呀」", "咬字软", "偶尔结巴", "笑起来喘"]
RISK = ["平稳", "观察", "高危", "濒临崩盘"]
GENDER = ["女性", "男性", "不指定"]
ENDING = ["一直好下去", "允许分手结局", "由我指定"]
TEXT_KEYS = ["name", "pet", "title", "myName", "roleCustom", "extra",
             "catchphrase", "birth", "time", "place", "bazi", "taboo"]


def _b64d(s):
    if not s:
        return ""
    s = s.replace("-", "+").replace("_", "/")
    s += "=" * (-len(s) % 4)
    return base64.b64decode(s).decode("utf-8", "replace")


def _pick(lst, ch):
    try:
        i = int(ch, 36)
    except ValueError:
        return ""
    return lst[i - 1] if 1 <= i <= len(lst) else ""


def _mask(lst, s):
    try:
        m = int(s, 36)
    except ValueError:
        return []
    return [lst[i] for i in range(len(lst)) if m & (1 << i)]


def _extract_uid(raw):
    idx = raw.find("uid=")
    if idx >= 0:
        raw = raw[idx + 4:]
        for sep in ("&", "#", " "):
            if sep in raw:
                raw = raw.split(sep)[0]
    return raw.strip()


def decode(raw):
    uid = _extract_uid(raw)
    parts = uid.split(".")
    if len(parts) != 3 or parts[0] != "LP1" or len(parts[1]) < 11:
        raise ValueError("不是 LP1 格式的 UID")
    o = parts[1]
    out = {
        "role": _pick(ROLE, o[0]),
        "stage": _pick(STAGE, o[1]),
        "traits": _mask(TRAITS, o[2:5]),
        "mbti": _pick(MBTI, o[5]),
        "zodiac": _pick(ZODIAC, o[6]),
        "voice": _pick(VOICE, o[7]),
        "speed": _pick(SPEED, o[8]),
        "habits": _mask(HABITS, o[9:11]),
        "riskLevel": _pick(RISK, o[11]) if len(o) > 11 else "",
        "riskPct": int(o[12:14], 36) if len(o) > 13 else 0,
        "gender": _pick(GENDER, o[14]) if len(o) > 14 else "",
        "favor": (int(o[15:17], 36) - 1) if len(o) > 16 and int(o[15:17], 36) > 0 else None,
        "ending": _pick(ENDING, o[17]) if len(o) > 17 else "",
    }
    texts = parts[2].split("~")
    for i, k in enumerate(TEXT_KEYS):
        out[k] = _b64d(texts[i] if i < len(texts) else "")
    return out


def _b64e(s):
    if not s:
        return ""
    return base64.b64encode(s.encode("utf-8")).decode("ascii").replace("+", "-").replace("/", "_").rstrip("=")


def _pad(n, ln):
    s = ""
    n = int(n)
    digits = "0123456789abcdefghijklmnopqrstuvwxyz"
    while n:
        s = digits[n % 36] + s
        n //= 36
    s = s or "0"
    return s.rjust(ln, "0")[-ln:]


def encode(data):
    def ix(lst, v):
        return lst.index(v) + 1 if v in lst else 0

    def mk(lst, arr):
        m = 0
        for i, v in enumerate(lst):
            if v in arr:
                m |= 1 << i
        return m

    o = ""
    o += _pad(ix(ROLE, data.get("role", "")), 1)
    o += _pad(ix(STAGE, data.get("stage", "")), 1)
    o += _pad(mk(TRAITS, data.get("traits", []) or []), 3)
    o += _pad(ix(MBTI, data.get("mbti", "")), 1)
    o += _pad(ix(ZODIAC, data.get("zodiac", "")), 1)
    o += _pad(ix(VOICE, data.get("voice", "")), 1)
    o += _pad(ix(SPEED, data.get("speed", "")), 1)
    o += _pad(mk(HABITS, data.get("habits", []) or []), 2)
    try:
        pct = int(data.get("riskPct") or 0)
    except (TypeError, ValueError):
        pct = 0
    o += _pad(ix(RISK, data.get("riskLevel", "")), 1)
    o += _pad(max(0, min(100, pct)), 2)
    o += _pad(ix(GENDER, data.get("gender", "")), 1)
    favor = data.get("favor")
    o += _pad(0 if favor is None else max(0, min(100, int(favor))) + 1, 2)
    o += _pad(ix(ENDING, data.get("ending", "")), 1)
    texts = [_b64e(str(data.get(k, "") or "")) for k in TEXT_KEYS]
    return "LP1." + o + "." + "~".join(texts)


def main():
    if len(sys.argv) < 3:
        print(__doc__)
        return 2
    cmd, payload = sys.argv[1], sys.argv[2]
    try:
        if cmd == "decode":
            print(json.dumps(decode(payload), ensure_ascii=False, indent=2))
        elif cmd == "encode":
            print(encode(json.loads(payload)))
        else:
            print(__doc__)
            return 2
    except Exception as exc:  # noqa: BLE001
        print(f"失败：{exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())