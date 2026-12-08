#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""环境自检：Python / ffmpeg / 剪映版本，并判定三项自动化能力是否可用。

只读操作，不修改任何文件。剪映版本从本机注册表与安装目录实测读取，
不依赖文档记忆——因为剪映的草稿格式没有官方 schema，版本兼容必须现测。

用法：
    python scripts/check_env.py
    python scripts/check_env.py --json
"""

import argparse
import json
import os
import platform
import shutil
import subprocess
import sys

CAP_RULES = [
    # (能力, 最低版本, 最高版本(含), 说明)
    ("草稿生成（写明文 draft_info.json）", 5, None, "写入方向不依赖草稿加密"),
    ("模板模式（读 draft_content.json）", 5, 5.9, "剪映 6.0 起草稿加密，读取直接失败"),
    ("批量自动导出（UI 自动化）", 5, 6, "剪映 7 及以上隐藏了导出控件"),
]


def run_ps(cmd, timeout=20):
    """运行 PowerShell 并返回 stdout（UTF-8 解码，失败返回空串）。"""
    try:
        out = subprocess.run(
            ["powershell", "-NoProfile", "-NonInteractive", "-Command", cmd],
            capture_output=True, timeout=timeout,
        )
        txt = out.stdout.decode("utf-8-sig", errors="ignore")
        return txt.strip()
    except Exception:
        return ""


def find_jianying_versions():
    """找出剪映专业版与第三方草稿客户端的版本。

    返回 (main, others)：
      main   —— 剪映专业版本体，[(名称, 版本, 路径)]
      others —— 「剪映小助手」这类第三方客户端，[(名称, 版本, 路径)]
    两者的版本号含义完全不同，绝不能混用：客户端 5.0.1 不代表剪映是 5.0.1。
    """
    main, others = [], []
    if platform.system() != "Windows":
        return main, others

    ps = (
        "$keys=@('HKLM:\\Software\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\*',"
        "'HKLM:\\Software\\WOW6432Node\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\*',"
        "'HKCU:\\Software\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\*');"
        "Get-ItemProperty $keys -ErrorAction SilentlyContinue | "
        "Where-Object { $_.DisplayName -match '剪映|Jianying|CapCut' } | "
        "Select-Object DisplayName,DisplayVersion,InstallLocation | ConvertTo-Json -Compress"
    )
    raw = run_ps(ps)
    items = []
    if raw:
        try:
            items = json.loads(raw)
            if isinstance(items, dict):
                items = [items]
        except Exception:
            items = []

    for item in items:
        name = item.get("DisplayName") or ""
        ver = (item.get("DisplayVersion") or "").strip()
        path = item.get("InstallLocation") or ""
        if not name or not ver:
            continue
        if "助手" in name or "小助手" in name:
            others.append((name, ver, path))
        elif any(k in name for k in ("剪映专业版", "JianyingPro", "CapCut", "剪映")):
            main.append((name, ver, path))

    # 兜底：注册表拿不到时，直接扫安装目录里的 exe 文件版本
    if not main:
        for base in [
            os.path.join(os.environ.get("ProgramFiles", ""), "JianyingPro"),
            os.path.join(os.environ.get("ProgramFiles(x86)", ""), "JianyingPro"),
            os.path.join(os.environ.get("LOCALAPPDATA", ""), "JianyingPro"),
        ]:
            if not os.path.isdir(base):
                continue
            for root, _dirs, files in os.walk(base):
                for f in files:
                    if f.lower().endswith(".exe") and "jianyingpro" in f.lower():
                        p = os.path.join(root, f)
                        q = p.replace("'", "''")
                        ver = run_ps("(Get-Item -LiteralPath '%s').VersionInfo.ProductVersion" % q)
                        if ver:
                            main.append(("剪映专业版", ver.split()[0], p))
                        break
                if main:
                    break
    return main, others


def parse_major(ver):
    """把 '11.9.3.14954' 解析成 (11, 9) 便于比较。"""
    nums = []
    for part in str(ver).replace("-", ".").split("."):
        digits = "".join(ch for ch in part if ch.isdigit())
        if digits == "":
            break
        nums.append(int(digits))
        if len(nums) >= 2:
            break
    while len(nums) < 2:
        nums.append(0)
    return tuple(nums[:2])


def capability_matrix(ver_tuple):
    rows = []
    for name, lo, hi, note in CAP_RULES:
        ok = ver_tuple >= (lo, 0) and (hi is None or ver_tuple <= parse_major(str(hi)))
        rows.append({"capability": name, "ok": ok, "note": note})
    return rows


def main():
    ap = argparse.ArgumentParser(description="口播流水线环境自检")
    ap.add_argument("--json", action="store_true", help="输出 JSON")
    args = ap.parse_args()

    report = {"python": {}, "ffmpeg": {}, "jianying": {}, "verdict": ""}

    # Python
    py_ver = platform.python_version()
    report["python"] = {
        "version": py_ver,
        "ok": sys.version_info >= (3, 10),
        "note": "脚本只用标准库，3.10+ 即可",
    }

    # ffmpeg / ffprobe
    for name in ("ffmpeg", "ffprobe"):
        path = shutil.which(name)
        ok = bool(path) and os.path.getsize(path) > 0  # 0 字节是 WinGet shim，不可用
        report["ffmpeg"][name] = {"path": path or "", "ok": ok}
    report["ffmpeg"]["note"] = "Windows 上若命中 0 字节 shim 视为不可用，需指向真实 exe"

    # 剪映本体
    main, others = find_jianying_versions()
    report["third_party_clients"] = [
        {"name": n, "version": v, "path": p} for n, v, p in others
    ]
    if main:
        name, ver, path = main[0]
        vt = parse_major(ver)
        report["jianying"] = {
            "found": True,
            "name": name,
            "version": ver,
            "major": "%d.%d" % vt,
            "path": path,
            "capabilities": capability_matrix(vt),
        }
    else:
        report["jianying"] = {
            "found": False,
            "note": "未检测到剪映专业版本体。第三方客户端（如剪映小助手）的版本号不代表剪映版本，请手动确认剪映版本后对照 TIMELINESS.md 第一节",
        }

    # 总判定
    caps = report["jianying"].get("capabilities", [])
    usable = [c["capability"] for c in caps if c["ok"]]
    if not report["jianying"]["found"]:
        report["verdict"] = "剪映版本未知，先确认真实版本再选路线"
    elif len(usable) == len(caps):
        report["verdict"] = "三项能力均可用（低版本剪映），优先手动验证后再跑批"
    elif len(usable) == 1:
        report["verdict"] = "仅草稿生成可用：走「写明文草稿 + 手动导出」"
    else:
        report["verdict"] = "按下列能力表逐项选择可用路线"

    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
        return

    print("=" * 62)
    print("口播流水线 · 环境自检")
    print("=" * 62)
    print("[Python] %s  %s" % (report["python"]["version"], "OK" if report["python"]["ok"] else "需 3.10+"))
    for name in ("ffmpeg", "ffprobe"):
        info = report["ffmpeg"][name]
        print("[%s] %s" % (name.ljust(7), ("OK  " + info["path"]) if info["ok"] else "未找到可用版本"))

    print("-" * 62)
    if report["jianying"]["found"]:
        j = report["jianying"]
        print("[剪映] %s  v%s（主版本 %s）" % (j["name"], j["version"], j["major"]))
        for c in j["capabilities"]:
            print("   %s %-36s %s" % ("√" if c["ok"] else "×", c["capability"], c["note"]))
    else:
        print("[剪映] 未检测到剪映专业版本体，请手动核对 TIMELINESS.md 第一节")
    if report["third_party_clients"]:
        print("[第三方客户端] 以下版本号与剪映无关，不可用于兼容判断：")
        for c in report["third_party_clients"]:
            print("   - %s v%s" % (c["name"], c["version"]))
    print("-" * 62)
    print("建议路线：" + report["verdict"])
    print("提醒：本文结论按 2026-12-08 口径，强制复验日期 2027-03-08。")


if __name__ == "__main__":
    main()
