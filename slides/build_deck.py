"""Build the workshop summary deck from the leaderboard snapshot.

Standard library only. Usage (from the repository root):

    python3 slides/build_deck.py

Writes, next to this script:
  * heart_extrap_hist.svg, transfer_rho.svg, t3_drop.svg   charts, drawn from the CSV
  * deck.html                                               16:9 slides; open in a browser,
                                                            or print to PDF (one slide per page)
"""
import csv
import html
import statistics as st
from decimal import Decimal, ROUND_HALF_UP
from collections import Counter
from pathlib import Path

HERE = Path(__file__).parent
CSV = HERE.parent / "data" / "leaderboard_snapshot_2026-11-27.csv"

BLUE = "#2a78d6"     # categorical slot 1
ORANGE = "#eb6834"   # categorical slot 2, used only to single out one bar or line
INK = "#0b0b0b"
INK2 = "#52514e"
GRID = "#d9d8d3"
FONT = "font-family='-apple-system, Segoe UI, Helvetica, Arial, sans-serif'"


def num(x):
    return float(x) if x not in ("", None) else None


def ranks(a):
    order = sorted(range(len(a)), key=lambda i: -a[i])
    r = [0.0] * len(a)
    i = 0
    while i < len(order):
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
    n_ = sum((x - ma) * (y - mb) for x, y in zip(ra, rb))
    d = (sum((x - ma) ** 2 for x in ra) * sum((y - mb) ** 2 for y in rb)) ** 0.5
    return round(n_ / d, 2)


def text(x, y, s, size=14, fill=INK2, anchor="start", weight="400"):
    return (f"<text x='{x}' y='{y}' {FONT} font-size='{size}' fill='{fill}' "
            f"text-anchor='{anchor}' font-weight='{weight}'>{html.escape(str(s))}</text>")


def load():
    rows = list(csv.DictReader(open(CSV, encoding="utf-8")))
    p3 = [r for r in rows if r["phase"] == "P3_test" and r["kind"] == "official"]
    p2 = [r for r in rows if r["phase"] == "P2_frozen" and r["kind"] == "official"]
    return p3, p2


def heart_hist(p3):
    vals = [num(r["t2_heart_extrap_e12_5"]) for r in p3 if num(r["t2_heart_extrap_e12_5"]) is not None]
    h = Counter(int(v // 5 * 5) for v in vals)
    bins = list(range(20, 85, 5))
    W, H, L, R, T, B = 760, 380, 56, 20, 20, 52
    pw, ph = W - L - R, H - T - B
    ymax = 100
    bw = pw / len(bins)
    out = [f"<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 {W} {H}' width='{W}' height='{H}' role='img' "
           f"aria-label='Histogram of T2 heart extrapolation test scores; {sum(v < 50 for v in vals)} of {len(vals)} teams below the floor of 50'>"]
    for g in (0, 25, 50, 75, 100):
        y = T + ph - g / ymax * ph
        out.append(f"<line x1='{L}' x2='{W - R}' y1='{y:.1f}' y2='{y:.1f}' stroke='{GRID}' stroke-width='1'/>")
        out.append(text(L - 8, y + 4, g, 12, INK2, "end"))
    for i, b in enumerate(bins):
        c = h.get(b, 0)
        x = L + i * bw + 1
        bh = c / ymax * ph
        col = ORANGE if b < 50 else BLUE
        if c:
            out.append(f"<path d='M{x:.1f},{T + ph:.1f} V{T + ph - bh + 4:.1f} q0,-4 4,-4 H{x + bw - 6:.1f} q4,0 4,4 V{T + ph:.1f} Z' fill='{col}'/>")
            out.append(text(x + (bw - 2) / 2, T + ph - bh - 6, c, 12, INK, "middle"))
        out.append(text(x + (bw - 2) / 2, T + ph + 18, b, 12, INK2, "middle"))
    xf = L + bins.index(50) * bw
    out.append(f"<line x1='{xf:.1f}' x2='{xf:.1f}' y1='{T}' y2='{T + ph}' stroke='{INK}' stroke-width='2' stroke-dasharray='5 4'/>")
    out.append(text(xf + 8, T + 14, "floor = 50 (copy the last stage)", 13, INK, "start", "600"))
    out.append(text(L + pw / 2, H - 8, "Test score on T2 heart extrapolation (E12.5), 5-point bins", 13, INK2, "middle"))
    out.append(text(14, T + ph / 2, "teams", 13, INK2, "middle").replace("<text ", f"<text transform='rotate(-90 14 {T + ph / 2})' "))
    out.append("</svg>")
    return "\n".join(out), sum(v < 50 for v in vals), len(vals)


def transfer(p3, p2):
    key = lambda r: (r["team"], r["org"])
    m = {key(r): r for r in p2}
    both = [r for r in p3 if key(r) in m]
    pairs = [("Total", "total", "total"),
             ("T1  E10.5 → E12.5", "t1_e10_5", "t1_e12_5"),
             ("T2 heart extrap  E10.5 → E12.5", "t2_heart_extrap_e10_5", "t2_heart_extrap_e12_5"),
             ("T2 embryo interp  E7.5 → E7.75", "t2_embryo_interp_e7_5", "t2_embryo_interp_e7_75"),
             ("T3  Gata4 KO → β-catenin KO", "t3_gata4", "t3_bcatenin")]
    res = []
    for label, c2, c3 in pairs:
        b = [r for r in both if num(r[c3]) is not None and num(m[key(r)][c2]) is not None]
        res.append((label, spearman([num(m[key(r)][c2]) for r in b], [num(r[c3]) for r in b]), len(b)))
    W, rowh, L, R, T = 760, 52, 300, 60, 16
    H = T + rowh * len(res) + 44
    pw = W - L - R
    out = [f"<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 {W} {H}' width='{W}' height='{H}' role='img' "
           f"aria-label='Spearman rank correlation between frozen validation and test scores by board'>"]
    for g in (0, 0.25, 0.5, 0.75, 1.0):
        x = L + g * pw
        out.append(f"<line x1='{x:.1f}' x2='{x:.1f}' y1='{T}' y2='{T + rowh * len(res)}' stroke='{GRID}' stroke-width='1'/>")
        out.append(text(x, T + rowh * len(res) + 18, f"{g:.2f}", 12, INK2, "middle"))
    for i, (label, rho, n) in enumerate(res):
        y = T + i * rowh + 12
        col = ORANGE if label.startswith("T3") else BLUE
        bwid = max(rho, 0) * pw
        out.append(f"<path d='M{L},{y} H{L + bwid - 4:.1f} q4,0 4,4 V{y + 20} q0,4 -4,4 H{L} Z' fill='{col}'/>")
        out.append(text(L - 10, y + 17, label, 14, INK, "end"))
        out.append(text(L + bwid + 8, y + 17, f"ρ = {rho:.2f}  (n = {n})", 13, INK, "start", "600"))
    out.append(text(L + pw / 2, H - 4, "Spearman ρ between frozen-validation rank and test rank (1 = same order)", 13, INK2, "middle"))
    out.append("</svg>")
    return "\n".join(out), res, len(both)


def t3_drop(p3, p2):
    key = lambda r: (r["team"], r["org"])
    m3 = {key(r): (i + 1, r) for i, r in enumerate(p3)}
    rows = []
    for i, r in enumerate(p2[:10], 1):
        if key(r) in m3 and num(m3[key(r)][1]["t3_bcatenin"]) is not None:
            rows.append((i, m3[key(r)][0], num(r["t3_gata4"]), num(m3[key(r)][1]["t3_bcatenin"])))
    W, rowh, L, R, T = 760, 34, 230, 40, 30
    H = T + rowh * len(rows) + 46
    lo, hi = 45, 90
    sx = lambda v: L + (v - lo) / (hi - lo) * (W - L - R)
    out = [f"<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 {W} {H}' width='{W}' height='{H}' role='img' "
           f"aria-label='Task 3 score on validation (Gata4) versus test (beta-catenin) for the validation leaders'>"]
    for g in range(lo, hi + 1, 5):
        out.append(f"<line x1='{sx(g):.1f}' x2='{sx(g):.1f}' y1='{T - 6}' y2='{T + rowh * len(rows)}' stroke='{GRID}' stroke-width='1'/>")
        out.append(text(sx(g), T + rowh * len(rows) + 18, g, 12, INK2, "middle"))
    xf = sx(50)
    out.append(f"<line x1='{xf:.1f}' x2='{xf:.1f}' y1='{T - 6}' y2='{T + rowh * len(rows)}' stroke='{INK}' stroke-width='2' stroke-dasharray='5 4'/>")
    out.append(text(xf + 6, T - 12, "floor", 12, INK, "start", "600"))
    out.append(f"<circle cx='{sx(62):.1f}' cy='{T - 16}' r='5' fill='{BLUE}'/>")
    out.append(text(sx(62) + 10, T - 12, "validation (Gata4 KO)", 12, INK2))
    out.append(f"<circle cx='{sx(77):.1f}' cy='{T - 16}' r='5' fill='{ORANGE}'/>")
    out.append(text(sx(77) + 10, T - 12, "test (β-catenin KO)", 12, INK2))
    for i, (p2r, p3r, v, t) in enumerate(rows):
        y = T + i * rowh + rowh / 2
        out.append(f"<line x1='{sx(t):.1f}' x2='{sx(v):.1f}' y1='{y:.1f}' y2='{y:.1f}' stroke='{INK2}' stroke-width='2'/>")
        out.append(f"<circle cx='{sx(v):.1f}' cy='{y:.1f}' r='6' fill='{BLUE}' stroke='#fcfcfb' stroke-width='2'/>")
        out.append(f"<circle cx='{sx(t):.1f}' cy='{y:.1f}' r='6' fill='{ORANGE}' stroke='#fcfcfb' stroke-width='2'/>")
        out.append(text(L - 12, y + 5, f"validation #{p2r} → test #{p3r}", 13, INK, "end"))
    out.append(text(L + (W - L - R) / 2, H - 4, "Task 3 score (50 = predict the wild type unchanged)", 13, INK2, "middle"))
    out.append("</svg>")
    return "\n".join(out), rows


SLIDE_CSS = """
@page { size: 13.333in 7.5in; margin: 0; }
* { box-sizing: border-box; }
html, body { margin: 0; background: #e9e8e4; }
body { font-family: -apple-system, 'Segoe UI', Helvetica, Arial, 'PingFang SC', sans-serif; color: #0b0b0b; }
.slide { width: 13.333in; height: 7.5in; margin: 24px auto; background: #fcfcfb; padding: 0.55in 0.75in;
         position: relative; overflow: hidden; page-break-after: always; break-after: page; }
@media print { html, body { background: #fcfcfb; } .slide { margin: 0; } }
h1 { font-size: 44px; line-height: 1.12; margin: 0 0 18px; letter-spacing: -0.01em; }
h2 { font-size: 32px; line-height: 1.15; margin: 0 0 6px; letter-spacing: -0.01em; }
.kicker { font-size: 15px; text-transform: uppercase; letter-spacing: 0.08em; color: #52514e; margin-bottom: 10px; }
.sub { font-size: 19px; color: #52514e; margin: 0 0 22px; max-width: 11in; line-height: 1.4; }
.body { font-size: 20px; line-height: 1.45; }
.body li { margin: 0 0 12px; }
.cols { display: grid; grid-template-columns: 1.55fr 1fr; gap: 0.45in; align-items: start; }
.note { font-size: 16px; color: #52514e; line-height: 1.45; }
.big { font-size: 64px; font-weight: 700; line-height: 1; }
.foot { position: absolute; left: 0.75in; right: 0.75in; bottom: 0.32in; font-size: 12px; color: #52514e;
        display: flex; justify-content: space-between; }
table { border-collapse: collapse; font-size: 18px; width: 100%; }
th, td { padding: 9px 12px; border-bottom: 1px solid #d9d8d3; text-align: right; }
th:first-child, td:first-child { text-align: left; }
th { font-size: 14px; color: #52514e; font-weight: 600; text-transform: uppercase; letter-spacing: 0.04em; }
.hl td { font-weight: 700; }
svg { max-width: 100%; height: auto; }
"""


def slide(n, total, inner):
    return (f"<section class='slide'>{inner}<div class='foot'><span>Virtual Embryo Challenge 2026 · retrospective · "
            f"provisional leaderboard, 27 Nov 2026</span><span>{n} / {total}</span></div></section>")


def main():
    p3, p2 = load()
    hist_svg, below, nheart = heart_hist(p3)
    rho_svg, rho, nboth = transfer(p3, p2)
    drop_svg, drop = t3_drop(p3, p2)
    for name, svg in (("heart_extrap_hist.svg", hist_svg), ("transfer_rho.svg", rho_svg), ("t3_drop.svg", drop_svg)):
        (HERE / name).write_text(svg + "\n", encoding="utf-8")

    complete = [r for r in p3 if all(num(r[t]) is not None for t in ("t1", "t2", "t3"))]
    missing = len(p3) - len(complete)
    tot = [num(r["total"]) for r in p3]

    def med(track, col):
        v = [num(r[col]) for r in complete if r["track"] == track and num(r[col]) is not None]
        # round half up, so 198.95 prints as 199.0 (matching README.md and analysis/output.txt)
        return str(Decimal(str(st.median(v))).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP))

    def best(track):
        return f"{max(num(r['total']) for r in complete if r['track'] == track):.1f}"

    boards = [("T1 temporal, E12.5", "t1_e12_5"), ("T2 heart extrapolation, E12.5", "t2_heart_extrap_e12_5"),
              ("T2 embryo interpolation, E7.75", "t2_embryo_interp_e7_75"), ("T3 β-catenin knockout", "t3_bcatenin")]
    board_rows = ""
    for label, col in boards:
        v = [num(r[col]) for r in p3 if num(r[col]) is not None]
        cls = " class='hl'" if "heart" in label else ""
        board_rows += (f"<tr{cls}><td>{label}</td><td>{len(v)}</td><td>{sum(x < 50 for x in v)}</td>"
                       f"<td>{st.median(v):.1f}</td><td>{max(v):.1f}</td></tr>")

    slides = [
        "<div class='kicker'>NeurIPS 2026 · Virtual Embryo Challenge workshop</div>"
        "<h1>What the test leaderboard says,<br>why validation misled,<br>and what to do next time</h1>"
        f"<p class='sub'>A retrospective on the provisional test (P3) leaderboard as of 27 November 2026: {len(p3)} official teams, "
        "set against the frozen validation standings and the published scoring rules.</p>"
        "<p class='note'>Provisional: organisers are still checking entries, and official results are announced on 12 December. "
        "Nothing here names a winner.<br>Every number is reproducible from the public repository: github.com/GOAT858/vec-retrospective</p>",

        "<div class='kicker'>How to read the numbers</div><h2>50 means “did nothing”. 100 means “as good as the data allows”.</h2>"
        "<div class='cols'><div class='body'><ul>"
        "<li>Every metric is rescaled between a <b>floor</b> (copy the last stage, or the wild type for T3) and a <b>ceiling</b> (half the real target scored against its other half).</li>"
        "<li>Below 50 is worse than doing nothing, with no lower bound.</li>"
        "<li>A task score is the mean of a team's best score on each of its boards. Total = T1 + T2 + T3, out of 300.</li>"
        "<li><b>A missing board counts as zero.</b></li></ul></div>"
        "<div class='note'><b>Test boards</b><br>T1: E8.5, E9.5 → E12.5 (single-cell)<br>T2 heart: extrapolate to E12.5<br>"
        "T2 embryo: interpolate E7.75<br>T3: Mab21l2 KO (train), Gata4 KO (validation) → β-catenin KO (test)</div></div>",

        f"<div class='kicker'>Finding 1</div><h2>Heart extrapolation split the field</h2>"
        f"<p class='sub'>{below} of {nheart} teams scored below the floor on E12.5 heart extrapolation. "
        "The distribution is bimodal: a crowd just under 50, and a second group from 60 to 80.</p>"
        f"<div class='cols'><div>{hist_svg}</div><div class='note'><b>Why it was hard</b><br>"
        "• Nothing brackets E12.5, so interpolation has nothing to lean on.<br>"
        "• Composition changes: E8.5 and E9.5 share only 5 cell types; about two thirds of later cells are new types.<br>"
        "• Constant-velocity extrapolation lands below copy_last on every setting.<br>"
        "• Geometry is a quarter of T2: size and shape must change realistically too.</div></div>",

        "<div class='kicker'>The test boards at a glance</div><h2>Only one board put a quarter of teams below the floor</h2>"
        "<table><tr><th>Test board</th><th>Teams scored</th><th>Below floor</th><th>Median</th><th>Best</th></tr>"
        f"{board_rows}</table>"
        f"<p class='note' style='margin-top:22px'>Top of the board is tight: #1 {tot[0]:.1f}, #10 {tot[9]:.1f}, #30 {tot[29]:.1f} out of 300. "
        f"{missing} of {len(p3)} teams have no score on at least one task, and each missing board costs everything that board could have earned.</p>",

        f"<div class='kicker'>Finding 2</div><h2>Validation rank was a weak guide to test rank</h2>"
        f"<p class='sub'>{nboth} teams appear on both boards under the same name and affiliation. For knockouts, validation order says almost nothing about test order.</p>"
        f"<div class='cols'><div>{rho_svg}</div><div class='note'><b>Why T3 transferred worst</b><br>"
        "One training knockout (Mab21l2), one validation knockout (Gata4), and a test knockout of a different kind: "
        "β-catenin is a core Wnt effector, not a lineage transcription factor.<br><br>"
        "The baseline that assumes knockouts share one response (shift_transfer) scored 42.5 on validation, below doing nothing.</div></div>",

        "<div class='kicker'>Finding 2, up close</div><h2>Every matched validation leader lost knockout score on the test</h2>"
        f"<p class='sub'>Validation leaders, Task 3 on Gata4 (validation) vs β-catenin (test). Drops of "
        f"{min(v - t for _, _, v, t in drop):.1f} to {max(v - t for _, _, v, t in drop):.1f} points.</p>"
        f"{drop_svg}",

        "<div class='kicker'>Human Team vs Agent Team</div><h2>Level in the middle, apart at the top</h2>"
        "<table><tr><th>Teams scored on all 3 tasks</th><th>Teams</th><th>Best total</th><th>Median total</th><th>Median heart extrap</th><th>Median T3</th></tr>"
        f"<tr><td>Human</td><td>{sum(r['track'] == 'HUMAN' for r in complete)}</td><td>{best('HUMAN')}</td><td>{med('HUMAN', 'total')}</td><td>{med('HUMAN', 't2_heart_extrap_e12_5')}</td><td>{med('HUMAN', 't3')}</td></tr>"
        f"<tr><td>Agent</td><td>{sum(r['track'] == 'AGENT' for r in complete)}</td><td>{best('AGENT')}</td><td>{med('AGENT', 'total')}</td><td>{med('AGENT', 't2_heart_extrap_e12_5')}</td><td>{med('AGENT', 't3')}</td></tr></table>"
        "<p class='note' style='margin-top:22px'>The best nine teams overall are in the Human track. Agent entries are still subject to evidence checks "
        "(trajectory, prompts, harness), so this comparison is the most likely to move before 12 December.</p>",

        "<div class='kicker'>Lessons for entrants</div><h2>What would have helped most</h2><div class='body'><ul>"
        "<li><b>Cover every board first.</b> A floor-level file is worth 50 per board; a missing one is zero.</li>"
        "<li><b>Beat “do nothing” locally</b> before spending a submission. The floor was the strongest reference row almost everywhere.</li>"
        "<li><b>Hold out the way the test holds out:</b> a whole later stage, a whole different perturbation. Never a random cell split.</li>"
        "<li><b>Don't trust one validation example.</b> One knockout cannot separate perturbation biology from one perturbation's signature.</li>"
        "<li><b>Know your noise floor and pin the scorer version.</b> The scorer's seed alone moves T2 mmd_u by about ±1.2 skill points; a rotation bug was fixed on 2 October.</li>"
        "</ul></div>",

        "<div class='kicker'>For future editions</div><h2>Suggestions for organisers and benchmark designers</h2><div class='body'><ul>"
        "<li>Validate perturbations on more than one knockout, of different classes.</li>"
        "<li>After the close, publish test-board anchors and per-metric skills.</li>"
        "<li>Show the scorer version on every leaderboard row and score report.</li>"
        "<li>Fold answered questions back into the code (e.g. the T1 gene-panel docstring, aristoteleo/veckit#3).</li>"
        "<li>Group translations under one entry on the community resources list; show review status.</li>"
        "<li>Avoid moving deadlines forward; it costs most for students and early-career researchers.</li>"
        "</ul></div>",

        "<div class='kicker'>Sources and credits</div><h2>Built on official pages and community work</h2>"
        "<div class='cols'><div class='body' style='font-size:18px'><b>Official</b>: Leaderboard, Evaluation, Reference rows and Timeline pages at virtualembryo.ai/challenge; "
        "the veckit scorer and its issue tracker.<br><br><b>Community</b>: VecBench (Arjun Kode) · Virtual Embryo Intuition Lab, the veckit rotation audit, "
        "Val-to-test and Leaderboard Anatomy (Ivan Habib) · the rotation fix (Shashwat-srivastav).</div>"
        "<div class='note'><b>Reproduce every number</b><br><code>python3 analysis/analyze.py data/leaderboard_snapshot_2026-11-27.csv</code><br><br>"
        "<b>Rebuild these slides</b><br><code>python3 slides/build_deck.py</code><br><br>Full write-up in English and Chinese:<br>github.com/GOAT858/vec-retrospective</div></div>",
    ]
    body = "\n".join(slide(i + 1, len(slides), s) for i, s in enumerate(slides))
    (HERE / "deck.html").write_text(
        "<!doctype html><html lang='en'><head><meta charset='utf-8'><title>Virtual Embryo Challenge 2026: a retrospective</title>"
        f"<style>{SLIDE_CSS}</style></head><body>\n{body}\n</body></html>\n", encoding="utf-8")
    print(f"wrote deck.html ({len(slides)} slides) and 3 SVG charts")


if __name__ == "__main__":
    main()
