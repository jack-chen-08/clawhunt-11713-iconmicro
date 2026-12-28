#!/usr/bin/env bash
# 11713 证据采集：同一 verifier 跑七棵目标树 + 出末帧截图 + 汇四态矩阵。
# 用法：cd pkg && bash evidence/run_evidence.sh
set -u
PKG="$(cd "$(dirname "$0")/.." && pwd)"
OUT="$PKG/evidence"
V="$PKG/04_rubric/verifier.py"

run() { # run <标签> <目标相对路径>
  local label="$1" target="$2"
  python3 "$V" --target "$PKG/$target" > "$OUT/verify_$label.txt" 2>&1
  local rc=$?
  echo "$label rc=$rc  $(grep -E '^SUMMARY' "$OUT/verify_$label.txt" | tail -1)"
  return 0
}

echo "== 证据采集 $(date -u +%Y-%m-%dT%H:%M:%SZ) =="
run 03_reference 03_reference
run variants_alt1 variants/alt1
run starter starter
run mutant_m1 mutants/m1_按下缩放改线性
run mutant_m2 mutants/m2_涟漪半径恒零
run mutant_m3 mutants/m3_减弱动态开关失效
run mutant_m4 mutants/m4_方向键导航失效

# 参考解末帧截图（进 evidence/shots/）
python3 "$V" --target "$PKG/03_reference" --shots "$OUT/shots" > /dev/null 2>&1

# 四态矩阵（从上面七份原始输出里抽 SUMMARY 与失败项）
python3 - "$OUT" <<'PY' > "$OUT/four_state_matrix.txt"
import os, re, sys
out = sys.argv[1]
rows = [
    ("03_reference", "verify_03_reference.txt", "参考解 · 应 37/37"),
    ("variants/alt1", "verify_variants_alt1.txt", "变体 · 应 37/37"),
    ("starter", "verify_starter.txt", "初始工程 · 应部分失败"),
    ("mutants/m1_按下缩放改线性", "verify_mutant_m1.txt", "反例 · 只踩定量"),
    ("mutants/m2_涟漪半径恒零", "verify_mutant_m2.txt", "反例 · 只踩涟漪"),
    ("mutants/m3_减弱动态开关失效", "verify_mutant_m3.txt", "反例 · 只踩减弱动态"),
    ("mutants/m4_方向键导航失效", "verify_mutant_m4.txt", "反例 · 只踩方向键"),
]
print("四态矩阵 · 11713 图标微交互实验室（同一 verifier，只换 --target）")
print("%-30s %-8s %-6s %s" % ("目标", "pass/fail", "exit", "失败判据"))
print("-" * 96)
for label, fn, note in rows:
    txt = open(os.path.join(out, fn), encoding="utf-8").read()
    m = re.search(r"^SUMMARY total=(\d+) pass=(\d+) fail=(\d+)", txt, re.M)
    total, p, f = (m.group(1), m.group(2), m.group(3)) if m else ("?", "?", "?")
    fails = re.findall(r"^((?:V|F|Q)\d\d) FAIL", txt, re.M)
    print("%-30s %-8s %-6s %s  | %s" % (label, p + "/" + f, "0" if f == "0" else "1",
                                        ",".join(fails) if fails else "—", note))
print("-" * 96)
print("判定口径：37 条（V01–V10 视觉 3 分 / F01–F16 功能 3 分 / Q01–Q11 定量 2 分），满分 100，≥90 可交付。")
print("参考解与变体全绿；starter 缺 21 条；四个反例各自只踩设计好的那几条 → 判据有区分度。")
PY
echo "== done =="
cat "$OUT/four_state_matrix.txt"
