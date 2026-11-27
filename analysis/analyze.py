"""Reproduce every number in the Virtual Embryo Challenge 2026 retrospective.

Standard library only. Usage:

    python analysis/analyze.py data/leaderboard_snapshot_2026-11-27.csv

The CSV is a snapshot of the public, provisional leaderboard at
https://virtualembryo.ai/challenge/leaderboard taken on 2026-11-27, after final
submissions closed (25 Nov, 23:59 AoE) and before official results (12 Dec).
Scores are on the challenge's skill scale: 50 = floor (do nothing), 100 = ceiling.
"""
import csv
import statistics as st
import sys
from collections import Counter

P3_BOARDS = {
    "t1_e12_5": "T1 temporal (E12.5)",
    "t2_heart_extrap_e12_5": "T2 heart extrapolation (E12.5)",
    "t2_embryo_interp_e7_75": "T2 embryo interpolation (E7.75)",
    "t3_bcatenin": "T3 beta-catenin knockout",
}
TASKS = ["t1", "t2", "t3"]


def num(x):
    return float(x) if x not in ("", None) else None


def quantile(vals, p):
    v = sorted(x for x in vals if x is not None)
    if not v:
        return None
    i = (len(v) - 1) * p
    lo = int(i)
    hi = min(lo + 1, len(v) - 1)
    return round(v[lo] + (v[hi] - v[lo]) * (i - lo), 1)


def ranks(a):
    order = sorted(range(len(a)), key=lambda i: -a[i])
    r = [0] * len(a)
    i = 0
    while i < len(order):  # average ranks for ties
        j = i
        while j + 1 < len(order) and a[order[j + 1]] == a[order[i]]:
            j += 1
        for k in range(i, j + 1):
            r[order[k]] = (i + j) / 2 + 1
        i = j + 1
    return r


def spearman(a, b):
    ra, rb = ranks(a), ranks(b)
    ma, mb = st.mean(ra), st.mean(rb)
    num_ = sum((x - ma) * (y - mb) for x, y in zip(ra, rb))
    den = (sum((x - ma) ** 2 for x in ra) * sum((y - mb) ** 2 for y in rb)) ** 0.5
    return round(num_ / den, 2)


def describe(rows, col):
    v = [num(r[col]) for r in rows if num(r[col]) is not None]
    return {
        "n": len(v),
        "below_floor": sum(x < 50 for x in v),
        "p10": quantile(v, 0.1),
        "median": quantile(v, 0.5),
        "p90": quantile(v, 0.9),
        "max": quantile(v, 1),
    }


def main(path):
    rows = list(csv.DictReader(open(path, encoding="utf-8")))
    p3 = [r for r in rows if r["phase"] == "P3_test" and r["kind"] == "official"]
    p2 = [r for r in rows if r["phase"] == "P2_frozen" and r["kind"] == "official"]
    ref = [r for r in rows if r["kind"] == "reference"]

    print("== Field ==")
    print("P3 official teams by track:", dict(Counter(r["track"] for r in p3)))
    complete = [r for r in p3 if all(num(r[t]) is not None for t in TASKS)]
    print(f"P3 teams scored on all three tasks: {len(complete)} of {len(p3)}")
    print("Frozen P2 official teams:", len(p2))

    print("\n== P3 test boards (all official teams) ==")
    for col, name in P3_BOARDS.items():
        print(f"{name:34s}", describe(p3, col))
    print(f"{'Total (sum of T1+T2+T3)':34s}", describe(p3, "total"))

    print("\n== Top of the P3 board ==")
    tot = [num(r["total"]) for r in p3]
    print("#1, #10, #30 totals:", tot[0], tot[9], tot[29])
    for track in ("HUMAN", "AGENT"):
        c = [r for r in complete if r["track"] == track]
        print(
            f"{track}: complete n={len(c)}, best={num(c[0]['total'])}, "
            f"median total={st.median(num(r['total']) for r in c)}, "
            + ", ".join(
                f"median {name.split(' (')[0]}={st.median(v for r in c if (v := num(r[col])) is not None)}"
                for col, name in P3_BOARDS.items()
            )
            + f", heart-extrap below floor={sum((num(r['t2_heart_extrap_e12_5']) or 99) < 50 for r in c)}"
        )

    print("\n== Heart extrapolation histogram (5-point bins) ==")
    h = Counter(int(num(r["t2_heart_extrap_e12_5"]) // 5 * 5) for r in p3 if num(r["t2_heart_extrap_e12_5"]) is not None)
    for b in sorted(h):
        print(f"{b:>3}-{b + 4:<3} {'#' * (h[b] // 2)} {h[b]}")

    print("\n== Validation (frozen P2) -> test (P3) transfer ==")
    key = lambda r: (r["team"], r["org"])
    p2m = {key(r): r for r in p2}
    both = [r for r in p3 if key(r) in p2m]
    print(f"Teams matched by exact team name + affiliation: {len(both)}")
    pairs = [
        ("total", "total", "Total"),
        ("t1_e10_5", "t1_e12_5", "T1 E10.5 -> E12.5"),
        ("t2_heart_extrap_e10_5", "t2_heart_extrap_e12_5", "T2 heart extrap E10.5 -> E12.5"),
        ("t2_embryo_interp_e7_5", "t2_embryo_interp_e7_75", "T2 embryo interp E7.5 -> E7.75"),
        ("t3_gata4", "t3_bcatenin", "T3 Gata4 KO -> beta-catenin KO"),
    ]
    for c2, c3, label in pairs:
        b = [r for r in both if num(r[c3]) is not None and num(p2m[key(r)][c2]) is not None]
        rho = spearman([num(p2m[key(r)][c2]) for r in b], [num(r[c3]) for r in b])
        print(f"{label:34s} n={len(b):3d}  Spearman rho={rho}")

    p3rank = {key(r): i + 1 for i, r in enumerate(p3)}
    print("\nFrozen-P2 top 10 -> P3 position (absent = no match by name + affiliation):")
    for i, r in enumerate(p2[:10], 1):
        m = p3rank.get(key(r))
        t3 = next((x for x in p3 if key(x) == key(r)), None)
        extra = f" (T3 {r['t3_gata4']} -> {t3['t3_bcatenin']})" if t3 else ""
        print(f"  P2 #{i:<2} {r['team']:<20s} -> {('P3 #' + str(m)) if m else 'absent'}{extra}")
    p2rank = {key(r): i + 1 for i, r in enumerate(p2)}
    found = sum(key(r) in p2rank for r in p3[:20])
    print(f"P3 top 20 that also appear in frozen P2 under the same name + affiliation: {found}")

    print("\n== Reference rows (frozen P2 validation boards) ==")
    for r in ref:
        cells = {k: r[k] for k in ("t1_e10_5", "t2_heart_interp_e8_5", "t2_heart_extrap_e10_5", "t2_embryo_interp_e7_5", "t3_gata4") if r[k]}
        print(f"  {r['team']:32s} {cells}")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "data/leaderboard_snapshot_2026-11-27.csv")
