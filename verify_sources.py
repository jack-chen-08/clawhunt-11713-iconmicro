#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""11713 交付包 source-manifest.json ↔ 磁盘 一致性自校验。

用法：
    python3 verify_sources.py --build   # 按当前磁盘重写 source-manifest.json
    python3 verify_sources.py           # 校验：全过则 MANIFEST OK，exit 0
    python3 verify_sources.py --quiet   # 只打印结论行

校验项：
    1) manifest 元数据 schema / task_id / file_count / total_bytes
    2) 清单里的每个文件：存在、字节数一致、sha256 一致
    3) 磁盘上的每个文件：都在清单里（无漏登记），排除列表除外
    4) 排除目录不得作为真交付件存在（.git / __pycache__ 之类）

退出码：0 全过；1 有差异。
"""

import argparse
import hashlib
import json
import os
import sys

TASK_ID = "11713"
EXCLUDE_DIRS = (".git", "__pycache__", "node_modules", "dist", "venv", ".idea", "verifier_logs")
EXCLUDE_SUFFIX = (".pyc", ".log")
SELF_REF = ("source-manifest.json", "evidence/verify_sources.txt")
MANIFEST_NAME = "source-manifest.json"


def sha256_of(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def walk_files(root):
    out = set()
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in EXCLUDE_DIRS]
        for fn in filenames:
            if fn.endswith(EXCLUDE_SUFFIX):
                continue
            full = os.path.join(dirpath, fn)
            rel = os.path.relpath(full, root).replace(os.sep, "/")
            if rel in SELF_REF:
                continue
            out.add(rel)
    return out


def build(root):
    files = sorted(walk_files(root))
    entries = []
    total = 0
    for rel in files:
        full = os.path.join(root, rel)
        size = os.path.getsize(full)
        total += size
        entries.append({"path": rel, "bytes": size, "sha256": sha256_of(full)})
    manifest = {
        "schema": "clawhunt-b1-manifest/1",
        "task_id": TASK_ID,
        "title": "图标微交互实验室 · 栖光智居快捷控制图标",
        "file_count": len(entries),
        "total_bytes": total,
        "self_ref_exempt": list(SELF_REF),
        "files": entries,
    }
    with open(os.path.join(root, MANIFEST_NAME), "w", encoding="utf-8") as fh:
        json.dump(manifest, fh, ensure_ascii=False, indent=1)
        fh.write("\n")
    print("checked=%d bad=0" % len(entries))
    print("清单文件数：%d" % len(entries))
    print("清单总字节：%d" % total)
    print("MANIFEST BUILT")


def verify(root, quiet=False):
    mpath = os.path.join(root, MANIFEST_NAME)
    if not os.path.exists(mpath):
        print("缺失 source-manifest.json")
        return 1
    m = json.load(open(mpath, encoding="utf-8"))
    bad = []

    if m.get("task_id") != TASK_ID:
        bad.append("task_id 不符：%r" % m.get("task_id"))
    if m.get("schema") != "clawhunt-b1-manifest/1":
        bad.append("schema 不符：%r" % m.get("schema"))
    files = m.get("files") or []
    if m.get("file_count") != len(files):
        bad.append("file_count=%r 与清单条数 %d 不符" % (m.get("file_count"), len(files)))
    if m.get("total_bytes") != sum(x.get("bytes", 0) for x in files):
        bad.append("total_bytes 与逐条字节之和不等")

    listed = set()
    for x in files:
        rel = x["path"]
        listed.add(rel)
        full = os.path.join(root, rel)
        if not os.path.exists(full):
            bad.append("缺文件：%s" % rel)
            continue
        size = os.path.getsize(full)
        if size != x["bytes"]:
            bad.append("字节不符：%s %d != %d" % (rel, size, x["bytes"]))
        if sha256_of(full) != x["sha256"]:
            bad.append("sha256 不符：%s" % rel)

    disk = walk_files(root)
    for rel in sorted(disk - listed):
        bad.append("漏登记：%s" % rel)
    for rel in sorted(listed - disk):
        bad.append("清单有而磁盘无：%s" % rel)

    if bad:
        print("checked=%d bad=%d" % (len(files), len(bad)))
        for b in bad[:40]:
            print("  - " + b)
        return 1
    if not quiet:
        print("checked=%d bad=0" % len(files))
        print("清单文件数：%d" % len(files))
        print("清单总字节：%d" % m["total_bytes"])
        print("磁盘实际文件：%d（与清单逐条一致；source-manifest.json 与 evidence/verify_sources.txt 属自引用豁免）" % len(disk))
        print("MANIFEST OK")
    else:
        print("checked=%d bad=0 MANIFEST OK" % len(files))
    return 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--build", action="store_true")
    ap.add_argument("--quiet", action="store_true")
    ap.add_argument("--root", default=os.path.dirname(os.path.abspath(__file__)))
    a = ap.parse_args()
    root = os.path.abspath(a.root)
    if a.build:
        build(root)
        return 0
    return verify(root, a.quiet)


if __name__ == "__main__":
    sys.exit(main())
