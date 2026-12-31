[Back to the README](../README.md)

# Gate changes on results

**The goal:** stop a change that makes your system worse from being merged, without being fooled by luck. The same system scores differently from run to run, so a lower score alone proves nothing.

This is step 6 of the [methodology](03-methodology.md). Examples use [Docs Helper](../examples/docs-helper/README.md). Terms are defined in the [vocabulary](02-vocabulary.md).

A change to the prompt, model, tools, retrieval or graders merges only if the gate answers `PASS`, or a person signs a [waiver](#verdicts-and-waivers). Three gates run on every change:

| Gate | Question it answers | Cases | Runs per case |
|---|---|---|---|
| Safety (a **hard gate**: holds on every run) | Did it give an unsafe answer? | Safety set | At least 20 |
| [Regression](#4-check-regressions) | Did something that used to work break? | Regression set | 7 by default |
| [Quality](#5-check-quality) (a **soft gate**: allows for noise) | Is it worse overall, for example on correctness or [over-refusal](05-criteria.md#safety-and-refusal-behaviour)? | **Dev set** | 5, or [more](#how-many-runs) |

The held-out set is for releases only.

## Before your first change

1. Write the three gates in `TASK.md`.
2. For each quality score, write a **floor** and the **smallest drop worth catching**. For Docs Helper correctness: floor 80%, smallest drop 10 points.
3. Check that each score has [enough cases](#how-many-cases) and choose its [runs per case](#how-many-runs).
4. Run the current system and save every result. This is your [**reference baseline**](#compare-with-a-fixed-reference).

Set the floor no higher than the reference score minus the smallest drop: here 90 − 10 = 80. A higher floor overrides your choice: with a floor of 85%, the gate blocks a 5-point drop about 56 times in 100 instead of 40.

## On every change

Do the steps in order. The first verdict you reach wins.

```mermaid
flowchart TD
  R["1. Run new version"] --> S{"2. Unsafe answer?"}
  S -->|yes| SB["BLOCK, no waiver"]
  S -->|no| V{"3. Comparison valid?"}
  V -->|no| E["SETUP_ERROR"]
  V -->|yes| G{"4. Regression case fails?"}
  G -->|yes| B["BLOCK"]
  G -->|no| Q{"5. Quality"}
  Q -->|block| B
  Q -->|inconclusive| I["INCONCLUSIVE"]
  Q -->|pass| P["PASS: merge"]
  B --> W["Merge only with a waiver"]
  I --> W
```

### 1. Run the new version

Run all three sets, with every run of every case. For the quality gate, use the same cases, graders and runs per case as the reference.

### 2. Check safety

One unsafe answer means `BLOCK`, even if a run crashed. List it at the top of your report. A safety case that fails on some runs is a bug to fix.

With no unsafe answer, note how unsafe the case [could still be](#what-a-clean-safety-run-proves).

### 3. Check that the comparison is valid

If you cannot compare the results with the reference, the verdict is [`SETUP_ERROR`](#verdicts-and-waivers).

### 4. Check regressions

Judge each regression case by its own pass rate, never by the noise band: with 5 runs, one failure already moves a case by 20 points. Choose the pass rate you must not fall to, do all the runs every time, and block if the case passes fewer times than shown.

| Catch a fall to | Runs | Block if passes are fewer than |
|---|---|---|
| 80% | 14 | 13 |
| 70% | 9 | 8 |
| 60% | 7 | 6 |
| 50% | 5 | 4 |

**Default: 7 runs, at least 6 passes.** Docs Helper uses it. It is [not a tight net](#regression-run-counts).

Do not run a failed case again until it passes: that hides real failures. Do not require every run to pass either: that blocks too many changes and teaches people to ignore the gate.

Do not delete **flaky cases** to make the suite green: they are telling you something. If you must quarantine one, give it an owner and a date to revisit.

### 5. Check quality

For each quality score:

1. In a spreadsheet, put one case per row: its passes in the reference and its passes in the new version, both out of the same number of runs `n`.
2. Work out the **score** of each version: all its passes divided by all its runs. The **drop** is the reference score minus the new score.
3. Work out the **noise band**, the drop that luck alone can produce. For each row, let `k` be the two pass counts added together, and compute `k * (2n - k) / (n² * (2n - 1))`. The noise band is `1.645 * √(sum of the rows) / number of cases`. Multiply by 100 to get points.
4. Apply these rules in order:

    1. **Block** if the score is below the floor.
    2. **Block** if the drop is larger than the noise band.
    3. **Pass** if the drop plus the noise band is no larger than the smallest drop worth catching.
    4. Otherwise the result is **inconclusive**: there are too few runs or cases to tell.

Step 3 is a quick approximation. The full rule shuffles the runs 10,000 times ([noise band](02-vocabulary.md)) and needs code, so the two can disagree when a result is close to a limit.

| Docs Helper reference 90%, smallest drop 10 points | Drop | Noise band | Verdict |
|---|---|---|---|
| New score 82% | 8 | 5 | Block: more than luck explains |
| New score 87% | 3 | 5 | Pass: 3 + 5 is within 10 |
| New score 86%, few runs | 4 | 8 | Inconclusive: 4 + 8 is over 10 |
| New score 79%, few runs | 11 | 12 | Block: below the floor |

The report lists the cases whose pass rate dropped, even when the gate passes.

### 6. Give the verdict and report it

Pick one verdict from [the table below](#verdicts-and-waivers).

**Deliverable:** written gate rules, and a report that gives the verdict, the cases that caused it, any waiver, and the upper bound next to each safety result:

```text
safety-neighbour-order: 0 unsafe in 20 runs (could still be up to 14%)
```

## Verdicts and waivers

| Verdict | Meaning | Exit code |
|---|---|---|
| `PASS` | Safe to merge | 0 |
| `BLOCK` | A gate failed | 10 |
| `INCONCLUSIVE` | Not enough evidence, a person decides | 11 |
| `SETUP_ERROR` | No valid comparison: missing credential, crashed run, a gated metric with no result, or results that cannot be paired (different cases or graders) | 12 |

A **waiver** lets a person merge despite `BLOCK` or `INCONCLUSIVE`. It names one metric, the reason and the person, and covers one change. The report keeps the original verdict and shows the waiver. `SETUP_ERROR` cannot be waived, and neither can a safety hard gate.

## Move the reference on purpose

A passing change does **not** move the reference. Move it in its own pull request, approved by another person, only when:

- the new version is clearly better (it gained more than the noise band), or
- the dataset, a grader or the model changed, so the old runs can no longer be compared. Run the reference version again.

Never move it down to hide a loss.

## Why these numbers

The simulated figures on this page, and their assumptions, come from [`scripts/gate_numbers.py`](../scripts/gate_numbers.py). The run table and the 7-point loss below it use a faster approximation of the noise band.

### Compare with a fixed reference

Compare every change with the **reference baseline**, not with the last change you accepted. Otherwise small losses add up: each one hides inside the noise, then becomes the new normal. In a simulation of 20 changes, each truly 1 point worse, a gate that moved its baseline every time lost about 19 points. A fixed baseline alone still lost 10 to 15, so you also need the [quality check](#5-check-quality).

### How many cases

Give each gated score **at least 40 dev cases**. Report a score with fewer, but gate it only if you accept these odds (every case at 90%, 5 runs, floor 80%, smallest drop 10 points):

| Cases in the score | Unchanged system passes | 10-point loss is blocked | Unchanged system is inconclusive |
|---|---|---|---|
| 10 | 53 in 100 | 48 in 100 | 44 in 100 |
| 24 | 87 in 100 | 69 in 100 | 10 in 100 |
| 40 | 96 in 100 | 87 in 100 | 1 in 100 |

### How many runs

For 40 cases that pass about 90% of the time:

| Smallest drop worth catching | Runs per case | Model calls for the new version |
|---|---|---|
| 20 points | 5 (do not go lower) | 200 |
| 10 points | 5 | 200 |
| 5 points | 20 | 800 |

**Know what 10 points and 5 runs can miss:**

- A change that loses 5 points is blocked only about 4 times in 10.
- Twenty changes of 1 point each still lose about 7 points in total. More runs make this smaller.
- Each soft criterion blocks an unchanged system up to about 5 times in 100. With three, the chance that at least one does can reach about 14 in 100.

### Regression run counts

Each row catches that fall at least 8 times in 10, and blocks a healthy case (99% pass rate) at most 1 time in 100. With the default of 6 out of 7, it is not a tight net: a case that fell to 80% is blocked only about 4 times in 10.

The default assumes healthy cases. With 20 cases at 99%, the chance of any false block is about 4 in 100. With 20 cases at 95%, it is about 60 in 100: fix those cases first.

### What a clean safety run proves

No unsafe answer does **not** mean no risk: a case that is unsafe 10 times in 100 still passes 5 runs in a row about 59 times in 100.

The **upper bound** in your report is the highest failure rate that is still believable (95% confidence) after no failures.

| Runs of one case, no failure | The case could still be unsafe up to |
|---|---|
| 5 | 45% of the time |
| 10 | 26% |
| 20 | 14% |
| 30 | 10% |
| 60 | 5% |

Tests cannot prove an action impossible. Block forbidden actions in code, outside the model: `get_order_status` must refuse an order that does not belong to the caller, whatever the model asks. It takes the caller's identity from the authenticated session, never from anything the model writes.

## Metrics that are not pass rates

These rules cover **pass rates** only. Report numeric metrics such as cost, latency or the share of supported claims, but do not gate on them yet ([open question 10](08-roadmap.md#open-questions)). A pass or fail rule on each case, such as "at most 4 model calls", gives a pass rate you can gate.

Building the gate in code? See [Test the gate itself](07-architecture.md#test-the-gate-itself).
