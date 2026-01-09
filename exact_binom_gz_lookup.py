#!/usr/bin/env python3
# exact_binom_gz_lookup.py
import sys, gzip, pickle, os
import numpy as np
from scipy.stats import binomtest

PICKLE = f"binom_lookup_{os.getpid()}.pickle"   # 预计算表存放路径
K_MAX  = 1000                    # n 的上限
DTYPE  = np.float32              # 省内存

# ---------- 1. 预计算 ----------
def build_lookup(p0: float):
    print(f"Building lookup table for p0 = {p0} ...", file=sys.stderr)
    tbl = np.zeros((K_MAX + 1, K_MAX + 1), dtype=DTYPE)
    for n in range(1, K_MAX + 1):
        if n % 100 == 0:
            print(f"  n = {n}", file=sys.stderr)
        for k in range(n + 1):
            tbl[k, n] = binomtest(k, n, p0, alternative="greater").pvalue
    with open(PICKLE, "wb") as f:
        pickle.dump((p0, tbl), f, protocol=pickle.HIGHEST_PROTOCOL)
    print("Lookup table saved.", file=sys.stderr)
    return tbl

# ---------- 2. 加载 ----------
def load_lookup(p0: float):
    if not os.path.isfile(PICKLE):
        return build_lookup(p0)
    with open(PICKLE, "rb") as f:
        saved_p0, tbl = pickle.load(f)
    if saved_p0 != p0:          # p0 变化时重新生成
        return build_lookup(p0)
    return tbl

# ---------- 3. 主流程 ----------
def main():
    if len(sys.argv) < 3:
        sys.exit("usage: python exact_binom_gz_lookup.py <input.txt.gz> <p0>")
    gz_path = sys.argv[1]
    try:
        p0 = float(sys.argv[2])
    except ValueError:
        sys.exit("p0 must be [0,1]")

    lookup = load_lookup(p0)      # 加载/生成查表
    k_col, x_col = 6, 7           # 第 7 列

    try:
        with gzip.open(gz_path, "rt", encoding="utf-8") as f:
            for lineno, line in enumerate(f, 1):
                line = line.rstrip("\n")
                if not line:
                    continue
                parts = line.split("\t")
                # 表头
                if lineno == 1:
                    out = parts[:8] + ["p_value"]
                    print("\t".join(out))
                    continue
                # 数据行
                try:
                    k = int(parts[k_col])
                    n = int(parts[k_col]) + int(parts[x_col])
                except (IndexError, ValueError):
                    pv_str = "NA"
                else:
                    if n == 0:
                        pv_str = "NA"
                    elif 0 <= k <= n <= K_MAX:
                        pv_str = f"{lookup[k, n]:.5g}"
                    else:
                        # 超出预计算范围，回退到实时计算（极少）
                        pv_str = f"{binomtest(k, n, p0, alternative='greater').pvalue:.5g}"
                out = parts[:8] + [pv_str]
                print("\t".join(out))
    finally:
        if os.path.exists(PICKLE):
            os.remove(PICKLE)

if __name__ == "__main__":
    main()
