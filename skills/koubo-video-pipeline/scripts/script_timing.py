#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""中文口播文案的字数-时长核算。

基准：故事型口播 4.0 字/秒（含情绪停顿），纯干货快节奏最多 4.5 字/秒。
按标点、空白之外的字符计数；连续英文/数字按 1 个"字"计。

用法：
    python scripts/script_timing.py --text "把成稿粘进来"
    python scripts/script_timing.py --file 成稿.md --target 60
    python scripts/script_timing.py --file 成稿.md --rate 4.5 --json
"""

import argparse
import json
import re
import string
import sys

PUNCT = set(string.punctuation) | set("，。、；：？！…—～·《》〈〉「」『』（）【】〔〕“”‘’\u3000\n\r 　")


def count_chars(text):
    """统计可念字符：中文逐字计，连续拉丁/数字算一个词。"""
    text = re.sub(r"\s+", " ", text)
    total = 0
    for token in re.findall(r"[\u4e00-\u9fff]|[A-Za-z0-9]+", text):
        total += 1
    return total


def analyze(text, rate, target=None):
    chars = count_chars(text)
    seconds = chars / rate if rate else 0
    result = {"chars": chars, "rate": rate, "seconds": round(seconds, 1)}
    if target:
        expect = target * rate
        low, high = expect * 0.92, expect * 1.08
        result["target"] = target
        result["expected_chars"] = round(expect)
        if chars < low:
            result["verdict"] = "CHECK"
            result["advice"] = "字数偏少，比目标短约 %.0f 字，可补一个具体案例细节" % (expect - chars)
        elif chars > high:
            result["verdict"] = "CHECK"
            result["advice"] = "字数偏多，需砍约 %.0f 字（先砍形容词与背景铺垫，不砍信息点）" % (chars - expect)
        else:
            result["verdict"] = "PASS"
            result["advice"] = "字数与目标时长匹配"
    return result


def main():
    ap = argparse.ArgumentParser(description="口播文案字数-时长核算")
    ap.add_argument("--text", help="直接传入文案")
    ap.add_argument("--file", help="从文件读取文案（支持 .md/.txt，自动去 Markdown 标记）")
    ap.add_argument("--target", type=float, help="目标时长（秒）")
    ap.add_argument("--rate", type=float, default=4.0, help="每秒字数，故事型 4.0，干货型最多 4.5")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()

    if args.text:
        text = args.text
    elif args.file:
        with open(args.file, encoding="utf-8", errors="ignore") as f:
            text = f.read()
        text = re.sub(r"`{1,3}|\*{1,3}|^#{1,6}\s*|^>\s*", "", text, flags=re.M)
    else:
        text = sys.stdin.read()

    r = analyze(text, args.rate, args.target)

    if args.json:
        print(json.dumps(r, ensure_ascii=False, indent=2))
        return

    print("可念字数：%d 字" % r["chars"])
    print("语速基准：%.1f 字/秒" % r["rate"])
    print("预计时长：%.1f 秒（约 %d 分 %02d 秒）" % (r["seconds"], int(r["seconds"] // 60), int(r["seconds"] % 60)))
    if args.target:
        print("目标时长：%.0f 秒 → 期望 %d 字" % (r["target"], r["expected_chars"]))
        print("判定：%s　%s" % (r["verdict"], r["advice"]))


if __name__ == "__main__":
    main()
