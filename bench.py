
# -*- coding: utf-8 -*-
from __future__ import annotations
import argparse, timeit, csv, re
from pathlib import Path
from typing import Dict, List
from search_algorithms import bmh_search, kmp_search, rabin_karp_search

POSSIBLE_ENCODINGS = ["utf-8", "utf-8-sig", "cp1251", "cp866", "latin-1"]

def read_text(path: Path) -> str:
    for enc in POSSIBLE_ENCODINGS:
        try:
            with open(path, "r", encoding=enc) as f:
                return f.read()
        except UnicodeDecodeError:
            continue
    with open(path, "rb") as f:
        return f.read().decode("utf-8", errors="replace")

def pick_existing_substring(text: str, min_len: int = 12, max_len: int = 24) -> str:
    t = re.sub(r"\s+", " ", text.strip())
    L = len(t)
    if L <= min_len:
        return t
    start = max(0, L // 3)
    length = min(max_len, max(min_len, L // 50))
    if start + length > L:
        start = L - length
    return t[start:start+length]

def pick_missing_substring(text: str) -> str:
    base = "нема_такого_рядка_"
    i = 1
    s = f"{base}{i:03d}"
    while s in text:
        i += 1
        s = f"{base}{i:03d}"
    return s

def run_bench(text: str, pattern: str, loops: int, repeat: int) -> Dict[str, float]:
    timers = {
        "Boyer-Moore (BMH)": timeit.Timer(lambda: bmh_search(text, pattern)),
        "KMP": timeit.Timer(lambda: kmp_search(text, pattern)),
        "Rabin-Karp": timeit.Timer(lambda: rabin_karp_search(text, pattern)),
    }
    results = {}
    for name, t in timers.items():
        best = min(t.repeat(repeat, loops))
        results[name] = best / loops
    return results

def main() -> None:
    ap = argparse.ArgumentParser(description="Бенчмарк пошуку підрядка")
    ap.add_argument("--a1", type=str, default="texts/стаття 1.txt")
    ap.add_argument("--a2", type=str, default="texts/стаття 2.txt")
    ap.add_argument("--loops", type=int, default=10)
    ap.add_argument("--repeat", type=int, default=5)
    ap.add_argument("--out", type=str, default="results.csv")
    args = ap.parse_args()

    t1 = read_text(Path(args.a1))
    t2 = read_text(Path(args.a2))

    p1_hit = pick_existing_substring(t1)
    p1_miss = pick_missing_substring(t1)
    p2_hit = pick_existing_substring(t2)
    p2_miss = pick_missing_substring(t2)

    rows = []
    for label, text, p_hit, p_miss in [
        ("article1", t1, p1_hit, p1_miss),
        ("article2", t2, p2_hit, p2_miss),
    ]:
        hit = run_bench(text, p_hit, args.loops, args.repeat)
        miss = run_bench(text, p_miss, args.loops, args.repeat)
        for case, data in [("found", hit), ("not_found", miss)]:
            for alg, sec in data.items():
                rows.append({
                    "article": label,
                    "case": case,
                    "algorithm": alg,
                    "pattern": p_hit if case=="found" else p_miss,
                    "time_sec": f"{sec:.8f}",
                })
                print(f"{label:9s} {case:10s} {alg:18s} -> {sec:.8f}s")

    with open(args.out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["article","case","algorithm","pattern","time_sec"])
        w.writeheader(); w.writerows(rows)
    print(f"Збережено CSV: {args.out}")

if __name__ == "__main__":
    main()
