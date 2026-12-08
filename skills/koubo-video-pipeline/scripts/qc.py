#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""成片质检：规格 / 时长 / 音轨 / 黑帧，输出 PASS·CHECK·FAIL 与 qc-report.json。

只依赖 ffprobe（可选 ffmpeg 做黑帧检测）。检查不到的项目会明确标 CHECK，
不会因为没检查而报 PASS。

用法：
    python scripts/qc.py --project <工程>/project.json
    python scripts/qc.py --video out.mp4 --w 1080 --h 1920 --expect 28
    python scripts/qc.py --video out.mp4 --black
"""

import argparse
import json
import os
import shutil
import subprocess
import sys


def probe(path):
    exe = shutil.which("ffprobe")
    if not exe or os.path.getsize(exe) == 0:
        return None
    cmd = [exe, "-v", "error", "-show_streams", "-show_format", "-of", "json", path]
    out = subprocess.run(cmd, capture_output=True, timeout=60)
    if out.returncode != 0:
        return None
    return json.loads(out.stdout.decode("utf-8", errors="ignore"))


def detect_black(path, min_dur=0.2):
    exe = shutil.which("ffmpeg")
    if not exe or os.path.getsize(exe) == 0:
        return None
    cmd = [exe, "-v", "error", "-i", path, "-vf", "blackdetect=d=%s:pix_th=0.10" % min_dur, "-f", "null", "-"]
    out = subprocess.run(cmd, capture_output=True, timeout=180)
    txt = out.stderr.decode("utf-8", errors="ignore")
    return txt.count("blackdetect") if txt else 0


def main():
    ap = argparse.ArgumentParser(description="成片质检")
    ap.add_argument("--project", help="project.json 路径")
    ap.add_argument("--video", help="直接指定成片")
    ap.add_argument("--w", type=int, help="期望宽度")
    ap.add_argument("--h", type=int, help="期望高度")
    ap.add_argument("--expect", type=float, help="期望时长（秒）")
    ap.add_argument("--black", action="store_true", help="运行黑帧检测（较慢）")
    args = ap.parse_args()

    proj = {}
    if args.project:
        with open(args.project, encoding="utf-8") as f:
            proj = json.load(f)
        args.video = args.video or os.path.join(os.path.dirname(args.project), proj.get("output", ""))
        c = proj.get("canvas", {})
        args.w = args.w or c.get("w")
        args.h = args.h or c.get("h")
        if args.expect is None and proj.get("captions"):
            args.expect = max(x["t1"] for x in proj["captions"])

    if not args.video or not os.path.exists(args.video):
        print("FAIL: 找不到成片文件：%s" % args.video)
        sys.exit(1)

    data = probe(args.video)
    if data is None:
        print("FAIL: ffprobe 不可用或无法解析该文件")
        sys.exit(1)

    v = next((s for s in data["streams"] if s["codec_type"] == "video"), None)
    a = next((s for s in data["streams"] if s["codec_type"] == "audio"), None)
    dur = float(data["format"].get("duration", 0))

    checks = []

    def add(name, status, detail):
        checks.append({"item": name, "status": status, "detail": detail})

    if v is None:
        add("视频轨", "FAIL", "无视频流")
    else:
        w, h = v.get("width"), v.get("height")
        if args.w and args.h:
            add("分辨率", "PASS" if (w, h) == (args.w, args.h) else "FAIL", "%sx%s（期望 %sx%s）" % (w, h, args.w, args.h))
        else:
            add("分辨率", "CHECK", "%sx%s（未给期望值）" % (w, h))
        fr = v.get("avg_frame_rate", "0/1")
        try:
            num, den = fr.split("/")
            fps = float(num) / float(den) if float(den) else 0
        except Exception:
            fps = 0
        add("帧率", "PASS" if 25 <= fps <= 31 else "CHECK", "%.2f fps" % fps)

    add("音频轨", "PASS" if a else "FAIL", "存在" if a else "无音轨，口播片必须有配音轨")

    if args.expect:
        diff = abs(dur - args.expect)
        add("时长一致性", "PASS" if diff <= 1.5 else "FAIL", "实际 %.2fs / 期望 %.2fs，偏差 %.2fs" % (dur, args.expect, diff))
    else:
        add("时长一致性", "CHECK", "实际 %.2fs（未给期望值）" % dur)

    if args.black:
        n = detect_black(args.video)
        if n is None:
            add("黑帧", "CHECK", "ffmpeg 不可用，未检测")
        else:
            add("黑帧", "PASS" if n == 0 else "CHECK", "检出 %d 段黑场" % n)
    else:
        add("黑帧", "CHECK", "未检测（加 --black 开启）")

    worst = "PASS"
    if any(c["status"] == "FAIL" for c in checks):
        worst = "FAIL"
    elif any(c["status"] == "CHECK" for c in checks):
        worst = "CHECK"

    report = {
        "video": os.path.abspath(args.video),
        "duration": round(dur, 2),
        "verdict": worst,
        "checks": checks,
    }
    out_path = os.path.join(os.path.dirname(os.path.abspath(args.video)), "qc-report.json")
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(report, f, ensure_ascii=False, indent=2)

    print("=" * 56)
    for c in checks:
        print("%-4s %-12s %s" % (c["status"], c["item"], c["detail"]))
    print("=" * 56)
    print("总判定：%s" % worst)
    print("报告：%s" % out_path)
    if worst != "PASS":
        print("提示：CHECK 项回改配置重渲，FAIL 项必须返工，不带病交付。")
    sys.exit(0 if worst == "PASS" else 2)


if __name__ == "__main__":
    main()
