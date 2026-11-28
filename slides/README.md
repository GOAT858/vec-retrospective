# Workshop summary slides

A 10-slide summary of the [retrospective](../README.md) for the NeurIPS 2026 Virtual Embryo Challenge workshop (12 December 2026). The numbers come from the provisional leaderboard of 27 November 2026, and nothing here names a winner.

**To present or print:** open [`deck.html`](deck.html) in a browser after downloading the repository. Each slide is 16:9, and printing to PDF gives one slide per page. To regenerate the charts and slides from the data:

```bash
python3 slides/build_deck.py
```

The charts below are the same files the deck uses, drawn by `build_deck.py` straight from [`data/leaderboard_snapshot_2026-11-27.csv`](../data/leaderboard_snapshot_2026-11-27.csv).

## 1. Heart extrapolation split the field

111 of 439 teams scored below the floor of 50 on T2 heart extrapolation to E12.5. No other test board had more than 25.

![Histogram of T2 heart extrapolation test scores, with 111 teams below the floor](heart_extrap_hist.svg)

## 2. Validation rank was a weak guide to test rank

Rank correlation between frozen validation and test scores, for teams on both boards under the same name and affiliation. Knockouts transferred worst.

![Spearman rank correlation by board: 0.43 total, 0.40 T1, 0.41 heart extrapolation, 0.42 embryo interpolation, 0.11 Task 3](transfer_rho.svg)

## 3. Every matched validation leader lost knockout score on the test

Task 3 on the Gata4 validation knockout versus the β-catenin test knockout, for the validation leaders that could be matched.

![Task 3 scores for nine validation leaders, all lower on the test knockout](t3_drop.svg)

## The rest of the deck

The slides also cover how the 50–100 score scale works, the test boards at a glance, Human Team versus Agent Team, lessons for entrants, suggestions for future editions, and sources. The full reasoning and caveats are in the [retrospective](../README.md) ([简体中文](../README.zh-CN.md)).
