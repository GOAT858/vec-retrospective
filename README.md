# Virtual Embryo Challenge 2026: a retrospective

**What the test leaderboard says, why validation scores misled people, and what to do differently next time.**

English · [简体中文](README.zh-CN.md) · [Workshop slides](slides/)

Final submissions closed on 25 November 2026. This guide reads the provisional test leaderboard as it stood on 27 November, sets it next to the frozen validation standings and the published scoring rules, and turns the result into practical lessons for entrants, workshop attendees and anyone planning a future edition.

> **Status of the numbers.** The leaderboard is provisional. The organisers are still checking entries against the rules, and official results are announced at the NeurIPS workshop on 12 December 2026. Nothing here names a winner, and positions may change. Every figure below comes from [`data/leaderboard_snapshot_2026-11-27.csv`](data/leaderboard_snapshot_2026-11-27.csv) and can be regenerated with [`analysis/analyze.py`](analysis/analyze.py) (standard-library Python, no dependencies). The full output is in [`analysis/output.txt`](analysis/output.txt).

---

## Summary

1. **Heart extrapolation decided the most.** On T2 heart extrapolation to E12.5, a quarter of teams (111 of 439) scored *below* the do-nothing floor. No other test board comes close. The T1 board has 5 below the floor, embryo interpolation 3 and β-catenin 25.
2. **Validation rank was a weak guide to test rank.** Across 145 teams that appear on both boards under the same name and affiliation, the rank correlation between frozen validation and test totals is ρ = 0.43. For Task 3 (Gata4 knockout → β-catenin knockout) it is **ρ = 0.11**, close to no relationship at all.
3. **The top is tight.** First place totals 248.0 and tenth 238.3, out of 300. Thirtieth is 233.9. Differences this small are comparable to the scorer's own sampling noise on single metrics (see [Reading small differences](#reading-small-differences)).
4. **Humans and agents were level in the middle and apart at the top.** Among teams that scored on all three tasks, the median totals are 199.7 (human) and 199.0 (agent). The best human total is 248.0 and the best agent total is 238.3. Agents trailed most on heart extrapolation (median 54.5 vs 60.5).
5. **Coverage cost more points than modelling.** 229 of 585 teams have no score on at least one task, and a missing board counts as zero. That is up to 100 points of total score that no model improvement can recover.
6. **The published baselines sat at or below the floor.** On validation, `pseudobulk_shift` scored 48.6 on T1 and 47.8 on heart extrapolation, and `shift_transfer` and `gene_ko` both scored 42.5 on the Gata4 knockout. "Do nothing" was a strong opponent, and simple "constant change" assumptions were worse than it.

---

## 1. How the challenge was scored, in one page

Three tasks, two tracks (Human Team and Agent Team), the same hidden tests for both.

| Task | Train on | Validation (P2 leaderboard) | Test (final ranking) |
|---|---|---|---|
| **T1** temporal expression | E8.5, E9.5 single-cell RNA | E10.5 | E12.5 |
| **T2** heart, extrapolation | E8.25, E8.75, E9.5 MERFISH | E10.5 | E12.5 |
| **T2** heart, interpolation | (as above) | E8.5 | *not tested* |
| **T2** embryo, interpolation | E6.75, E7.25, E8.0 | E7.5 | E7.75 |
| **T3** knockout | Mab21l2 KO at E9.5 + wild type | Gata4 KO, E8.75 | β-catenin KO, E8.75 |

**The scale.** Every metric is rescaled against two anchors measured on each board: a *floor* (`copy_last` for T1/T2, `wt_identity` for T3, meaning "predict no change") and a *ceiling* (half of the real target scored against its other half). The mapping is hyperbolic, so **50 means "same as doing nothing", 100 means "as good as the data itself allows"**, and a worse-than-nothing model drops below 50 without bound. A task score is the mean of the team's best score on each board in that task, and the total is T1 + T2 + T3 (maximum 300). A board with no score counts as zero.

**What each task rewarded** (from the evaluation page):

- **T1:** DE gene recovery 25%, direction of change 25%, cell-state distribution (MMD) 30%, gene–gene co-variation 20%.
- **T2:** four equal groups: expression change, cell-state distribution, tissue shape and growth scale, local spatial organisation. Geometry was a full quarter of the score.
- **T3:** response gene recovery 30%, response direction 25%, response magnitude 25%, cell-state distribution 20%. Absolute shape was deliberately *not* scored.

Two scoring choices shaped behaviour more than most entrants expected:

- **DE recovery and direction are scored against expression-level nulls.** A prediction that only knows which genes are highly expressed scored 0.61 on a naive DE overlap. That was more than the best real baseline at the time (0.17), so the metric subtracts that null. Likewise, the direction score is a partial correlation that removes reference expression level: submitting 0.99 × the reference had scored 0.31 before that control was added. Shortcuts that "look like" developmental change earn nothing.
- **Missing or NaN metrics are zero skill, not skipped.** A metric that cannot be computed takes the worst value, not a free pass.

---

## 2. What the test board looks like

Official teams only (585: 488 human, 97 agent). One partner team is excluded because it is listed as not eligible for prizes.

| Test board | Teams scored | Below floor (< 50) | 10th pct | Median | 90th pct | Best |
|---|---:|---:|---:|---:|---:|---:|
| T1 temporal, E12.5 | 453 | 5 | 67.1 | 74.7 | 81.7 | 89.0 |
| T2 heart extrapolation, E12.5 | 439 | **111** | 47.7 | 60.6 | 74.7 | 81.4 |
| T2 embryo interpolation, E7.75 | 419 | 3 | 65.6 | 70.0 | 80.2 | 84.2 |
| T3 β-catenin knockout | 442 | 25 | 50.9 | 67.0 | 74.9 | 79.9 |

### Heart extrapolation splits the field in two

```
 score   teams
 20-24    1
 30-34  #  3
 35-39  ## 4
 40-44  ####### 15
 45-49  ############################################ 88
 50-54  ############################### 63
 55-59  ################### 39
 60-64  ############################## 60
 65-69  ################################# 67
 70-74  ############################ 56
 75-79  ##################### 42
 80-84    1
```

The distribution is bimodal. A large group sits just under the floor (45–55), and a second group spreads from 60 to 80. In practice, a team either had a model that handled E10.5 → E12.5 or it did slightly *worse than copying E9.5/E10.5 forward*.

Why this board was hard, according to the organisers' own task notes:

- **Nothing brackets the target.** There is no stage between the last training data and E12.5, so interpolation has nothing to lean on.
- **The tissue changes composition, not just position.** In the T1 data, E8.5 and E9.5 share only five cell types, and about two thirds of the cells at the later stage are types that were not present before. Cells differentiate rather than drift. A model that moves existing cells forward is answering the wrong question.
- **Constant velocity overshoots.** The reference-rows page notes that a constant-velocity extrapolation fitted on the evaluation stages lands *below* `copy_last` on every setting, and the published `pseudobulk_shift` scored 47.8 on validation heart extrapolation.
- **Geometry is a quarter of the score.** Size and shape have to change realistically as well as expression. Copying the last stage keeps its geometry unchanged, and growing it by a guessed factor is penalised just as directly by the scale and shape terms.

### The top of the board

| Position | Total |
|---|---:|
| 1 | 248.0 |
| 10 | 238.3 |
| 20 | 236.0 |
| 30 | 233.9 |

Ten points separate first from tenth and four separate tenth from thirtieth. In the top 20, T1 is where totals separate most (81.1–89.0). T2 (77.9–82.8) and T3 (74.8–79.9) are compressed.

### Human Team vs Agent Team

Among teams scored on all three tasks:

| | Teams | Best total | Median total | Median T1 | Median heart extrap | Median embryo interp | Median T3 | Heart extrap below floor |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Human | 274 | 248.0 | 199.7 | 75.3 | 60.5 | 69.9 | 65.4 | 73 (27%) |
| Agent | 82 | 238.3 | 199.0 | 72.4 | 54.5 | 69.5 | 67.0 | 24 (29%) |

The typical agent entry matched the typical human entry almost exactly. Agents were slightly better on the knockout and slightly worse on T1 and heart extrapolation. The gap opens at the top: the best nine teams overall are all in the Human track, and the best agent total (238.3) would rank tenth among humans. Agent entries are also still subject to evidence checks (trajectory, prompts and harness), so this comparison is the most likely to move before 12 December.

---

## 3. Validation did not predict test, especially for knockouts

The frozen P2 board preserves validation standings as they were when the test phase opened on 27 October. Matching teams by exact team name *and* affiliation gives 145 teams on both boards.

| Comparison | Teams | Spearman ρ (validation rank vs test rank) |
|---|---:|---:|
| Total | 145 | 0.43 |
| T1: E10.5 → E12.5 | 122 | 0.40 |
| T2 heart extrapolation: E10.5 → E12.5 | 113 | 0.41 |
| T2 embryo interpolation: E7.5 → E7.75 | 113 | 0.42 |
| **T3: Gata4 KO → β-catenin KO** | **112** | **0.11** |

What happened to the validation leaders:

| Frozen P2 rank | Test rank | T3: Gata4 → β-catenin |
|---:|---:|---|
| 1 | 46 | 86.7 → 72.5 |
| 2 | 219 | 81.6 → 57.7 |
| 3 | 17 | 81.0 → 75.5 |
| 4 | 84 | 82.2 → 69.5 |
| 5 | 52 | 80.6 → 74.5 |
| 6 | 276 | 79.7 → 50.0 |
| 7 | 119 | 80.7 → 71.4 |
| 8 | 110 | 79.6 → 67.7 |
| 9 | 158 | 77.6 → 63.5 |

Every one of the nine matched validation leaders lost knockout score on the test, by 5.5 to 29.7 points. Only 2 of the test top 20 appear in the frozen P2 standings under the same name and affiliation. Many of the eventual leaders either entered late or did most of their work after P2 froze.

**Why T3 transferred so badly.** There was exactly one validation knockout (Gata4) and one training knockout (Mab21l2), and the test knockout (β-catenin) is a different kind of perturbation: a core Wnt signalling effector rather than a transcription factor in one lineage. The organisers' named baseline, `shift_transfer`, encodes the assumption that knockouts share a common response, and it scored 42.5 on validation, below doing nothing. Tuning against Gata4 was tuning against one example. Teams that fitted the shape of Gata4's response appear to have carried that shape into a perturbation that does not share it.

**Caveats.** Name matching misses teams that renamed or re-registered, and the frozen board only reflects work scored before 27 October. Test scores are each team's best of up to two final submissions, so they are not a like-for-like rerun of the validation file. A low correlation is still meaningful at this sample size, but it measures how well rankings carried over, not how much any single model generalised.

---

## 4. Lessons for entrants

These are drawn from the numbers above, the published scoring rules and the community tools that measured the scorer. They apply to this challenge's next edition and to similar biology benchmarks.

### Before modelling

- **Cover every board first.** A missing board is zero, and 229 teams lost points this way. A floor-level submission on every board is worth 50 per board, which no tuning elsewhere can make up. Submit something valid everywhere, then improve.
- **Beat "do nothing" before anything else.** On this challenge the floor was the strongest reference row on almost every validation board. Check every candidate model against `copy_last` or `wt_identity` locally before spending a slot.
- **Read the adversarial controls.** The organisers kept deliberately wrong predictions on the board (one average cell repeated, a random cube of the right size, a doubled reference). Each shows a shortcut the metrics punish. `ctrl_random_cube` once beat the floor on shape, which is why a structure gate was added. If your model resembles one of these, it will be scored like one.

### Building a local validation that means something

- **Hold out the way the test holds out.** The test asked for a later stage with new cell types, or a different knockout. A random cell-level split of training stages answers neither question. Hold out a whole stage, and for knockouts, hold out a whole perturbation.
- **Do not trust a single validation example.** One knockout cannot tell you whether your model learned perturbation biology or one perturbation's signature. Where only one exists, prefer models whose assumptions you can justify from biology over ones that fit it best.
- **Check that your local board ranks things at all.** Community tools such as *VecBench* and *Val-to-test* (see [Sources and credits](#6-sources-and-credits)) measure whether a local holdout's ranking survives a redraw of the target, and how it correlates with the leaderboard. An uninformative holdout looks the same as a working one until you check.

### Reading small differences

- **Know your noise floor.** VecBench reported that the scorer's own random seed alone moves T2 `mmd_u` by about ±1.2 skill points on released data, while the model-building seed moves a different set of metrics. A one-point difference between two candidates on one board may not be real.
- **Pin the scorer version.** The official scorer `veckit` had a real bug: about half of all proper rotations of the *same* point cloud were scored like mirror images on `sliced_wasserstein` and `occupancy_dice`, because PCA frames were not forced to be right-handed. It was reported in [aristoteleo/veckit#7](https://github.com/aristoteleo/veckit/issues/7) and fixed in [aristoteleo/veckit#9](https://github.com/aristoteleo/veckit/pull/9) on 2 October. Local scores from before and after that fix are not comparable. Record the version with every result.

### The final phase

- **Choose final submissions by rule, not by hope.** With two final submissions per board and no feedback, the choice matters. Pick a robust candidate and a higher-variance one, decided in advance from local evidence, rather than the two highest validation scores.
- **Watch the timeline page.** The final deadline moved *forward* by a week, from 2 December to 25 November, with notice on 16 November. Plan to finish early.

---

## 5. Suggestions for a future edition

Offered constructively, for the organisers and for anyone designing a similar benchmark.

- **Validate perturbations on more than one knockout.** With one validation knockout, the T3 leaderboard rewarded fitting one response. Two or three validation perturbations of different classes would make P2 rankings far more informative about the hidden test.
- **Publish test-board anchors and per-metric breakdowns after the close.** Validation anchors are public. Test anchors and per-metric skills for the final boards would let everyone run the analysis above per metric rather than per task.
- **Version-stamp every score.** Show the scorer version on each leaderboard row and in each score report, and announce metric changes (such as the open PSS/TSR change in [aristoteleo/veckit#6](https://github.com/aristoteleo/veckit/pull/6)) with a date and a before/after on the reference rows.
- **Close the loop on answered questions in the code.** [aristoteleo/veckit#3](https://github.com/aristoteleo/veckit/issues/3) asked whether the offline T1 scorer uses the 500-gene panel or all 32,285 genes. A maintainer answered on 19 August: T1 uses the full transcriptome, no score is affected, and the "500-gene" wording in `T1/metrics_v2.py` is a stale docstring. The issue and the docstring were both still unchanged at the time of writing, so anyone reading the code still meets the wrong description.
- **Make the community resources list reviewable.** Over 900 filings were listed by the end, many of them near-duplicates or the same item in many languages. Grouping translations under one entry and showing review status clearly would help newcomers find the few tools they need.
- **Avoid moving deadlines forward.** Even with notice, an earlier deadline costs most for teams with the least slack, often students and early-career researchers.

---

## 6. Sources and credits

**Official pages** (read on 27 November 2026):

- [Leaderboard](https://virtualembryo.ai/challenge/leaderboard): Test (P3), Frozen P2 and reference rows
- [Evaluation](https://virtualembryo.ai/challenge/evaluation): task definitions, metrics, weights, calibration anchors
- [Reference rows](https://virtualembryo.ai/challenge/baselines): floor, ceiling, baselines, adversarial controls
- [Timeline](https://virtualembryo.ai/challenge/timeline): phases and the deadline change
- [veckit](https://github.com/aristoteleo/veckit): the official local scorer and its issue tracker

**Community work this builds on.** Each one is listed on [Community resources](https://virtualembryo.ai/challenge/resources):

- *VecBench* (Arjun Kode): scorer and builder noise floors and holdout validity
- *Virtual Embryo Intuition Lab* and the `veckit` rotation audit (Ivan Habib), and the fix (Shashwat-srivastav)
- *Val-to-test* and *Leaderboard Anatomy* (Ivan Habib): pre-deadline analyses of validation→test transfer and of which metrics separate top teams. This retrospective complements them with the actual test results.

**Reproduce it:**

```bash
python3 analysis/analyze.py data/leaderboard_snapshot_2026-11-27.csv
```

The snapshot lists team names and affiliations as they appear on the public leaderboard, except that five fields containing an email address or a phone number are replaced with `[contact removed]`. It adds nothing else.

---

*Licence: CC BY 4.0 for the text, MIT for the script. Corrections welcome: open an issue.*
