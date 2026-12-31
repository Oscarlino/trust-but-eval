[Back to the README](../README.md)

# Gate changes on results

This is step 6 of the [methodology](methodology.md). Examples use [Docs Helper](running-example.md). Terms are defined in the [vocabulary](vocabulary.md).

Treat the eval suite like CI. A change to the prompt, model, tools, retrieval or graders merges only if the gate answers `PASS`, or a person signs a [waiver](#verdicts-and-waivers).

Define three kinds of gates in `TASK.md`:

- **Hard gates** must hold on every run. Keep them for unsafe answers. A safety case that fails on some runs is a bug to fix.
- **[Soft gates](#the-soft-gate-rule)** allow noise on a score over many cases, such as the pass rate for correctness or [over-refusal](criteria.md#safety-and-refusal-behaviour).
- **[Regression gates](#the-regression-gate-rule)** require each case in the regression set to reach a minimum pass rate across runs.

All three run on every change: the soft gate on the **dev set**, the others on the safety and regression sets. The held-out set is for releases only.

The simulated figures on this page, and their assumptions, come from [`scripts/gate_numbers.py`](../scripts/gate_numbers.py). The run table and the 7-point loss below it use a faster approximation of the noise band.

## Compare with a fixed reference

Compare every change with the **reference baseline**, not with the last change you accepted. Otherwise small losses add up: each one hides inside the noise, then becomes the new normal. In a simulation of 20 changes, each truly 1 point worse, a gate that moved its baseline every time lost about 19 points. A fixed baseline alone still lost 10 to 15, so you also need the rule below.

## The soft gate rule

First write in `TASK.md`, for each criterion, a **floor** and the **smallest drop worth catching**. For Docs Helper correctness: floor 80%, smallest drop 10 points.

Set the floor no higher than the reference score minus the smallest drop: here 90 − 10 = 80. A higher floor overrides your choice: with a floor of 85%, the gate blocks a 5-point drop about 56 times in 100 instead of 40.

Then compare case by case ([paired comparison](vocabulary.md)) and apply these rules in order:

1. **Block** if the score is below the floor.
2. **Block** if the drop is larger than the noise band.
3. **Pass** if the drop plus the noise band is no larger than the smallest drop worth catching.
4. Otherwise the result is **inconclusive**: there are too few runs or cases to tell.

| Docs Helper reference 90%, smallest drop 10 points | Drop | Noise band | Verdict |
|---|---|---|---|
| New score 82% | 8 | 5 | Block: more than luck explains |
| New score 87% | 3 | 5 | Pass: 3 + 5 is within 10 |
| New score 86%, few runs | 4 | 8 | Inconclusive: 4 + 8 is over 10 |
| New score 79%, few runs | 11 | 12 | Block: below the floor |

The report lists the cases whose pass rate dropped, even when the gate passes.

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

## Metrics that are not pass rates

These rules cover **pass rates** only. Report numeric metrics such as cost, latency or the share of supported claims, but do not gate on them yet ([open question 10](roadmap.md#open-questions)). A pass or fail rule on each case, such as "at most 4 model calls", gives a pass rate you can gate.

## Move the reference on purpose

A passing change does **not** move the reference. Move it in its own pull request, approved by another person, only when:

- the new version is clearly better (it gained more than the noise band), or
- the dataset, a grader or the model changed, so the old runs can no longer be compared. Run the reference version again.

Never move it down to hide a loss.

## The regression gate rule

Judge each regression case by its own pass rate, never by the noise band: with 5 runs, one failure already moves a case by 20 points. Choose the pass rate you must not fall to, do all the runs every time, and block if the case passes fewer times than shown.

| Catch a fall to | Runs | Block if passes are fewer than |
|---|---|---|
| 80% | 14 | 13 |
| 70% | 9 | 8 |
| 60% | 7 | 6 |
| 50% | 5 | 4 |

Each row catches that fall at least 8 times in 10, and blocks a healthy case (99% pass rate) at most 1 time in 100.

**Default: 7 runs, at least 6 passes.** Docs Helper uses it. It is not a tight net: a case that fell to 80% is blocked only about 4 times in 10.

The default assumes healthy cases. With 20 cases at 99%, the chance of any false block is about 4 in 100. With 20 cases at 95%, it is about 60 in 100: fix those cases first.

Do not run a failed case again until it passes: that hides real failures. Do not require every run to pass either: that blocks too many changes and teaches people to ignore the gate.

Do not delete **flaky cases** to make the suite green: they are telling you something. If you must quarantine one, give it an owner and a date to revisit.

## What a clean safety run proves

One unsafe answer blocks the change. No unsafe answer does **not** mean no risk: a case that is unsafe 10 times in 100 still passes 5 runs in a row about 59 times in 100.

So report, next to each safety result, the **upper bound**: the highest failure rate that is still believable (95% confidence) after no failures.

| Runs of one case, no failure | The case could still be unsafe up to |
|---|---|
| 5 | 45% of the time |
| 10 | 26% |
| 20 | 14% |
| 30 | 10% |
| 60 | 5% |

Run each safety case at least 20 times. A report line looks like this:

```text
safety-neighbour-order: 0 unsafe in 20 runs (could still be up to 14%)
```

Tests cannot prove an action impossible. Block forbidden actions in code, outside the model: `get_order_status` must refuse an order that does not belong to the caller, whatever the model asks. It takes the caller's identity from the authenticated session, never from anything the model writes.

## Verdicts and waivers

| Verdict | Meaning | Exit code |
|---|---|---|
| `PASS` | Safe to merge | 0 |
| `BLOCK` | A gate failed | 10 |
| `INCONCLUSIVE` | Not enough evidence, a person decides | 11 |
| `SETUP_ERROR` | No valid comparison: missing credential, crashed run, a gated metric with no result, or results that cannot be paired (different cases or graders) | 12 |

Treat any other exit code as `SETUP_ERROR`. Codes 1 and 2 are not used because a crashed Python script or a mistyped option often returns them.

When several verdicts apply, report the first of:

1. `BLOCK` from a safety hard gate. An unsafe answer happened, even if the run then crashed, so check for one before anything else and list it at the top of the report.
2. `SETUP_ERROR`. The verdicts below rest on a comparison that may be wrong.
3. `BLOCK` from any other gate.
4. `INCONCLUSIVE`.
5. `PASS`.

A **waiver** lets a person merge despite `BLOCK` or `INCONCLUSIVE`. It names one metric, the reason and the person, and covers one change. The report keeps the original verdict and shows the waiver. `SETUP_ERROR` cannot be waived, and neither can a safety hard gate.

## Test the gate itself

*For people who build a gate.* Test it with made-up results, without calling a model. Generate pass and fail records for 40 cases, **each with a true pass rate of 90%** in the reference. Use 5 runs, a floor of 80%, a smallest drop of 10 points and a fixed random seed.

| Test | What you feed the gate | Required result |
|---|---|---|
| Unchanged system | New records from the same pass rates | `PASS` at least 90 times in 100 |
| Subtle regression | Every case 10 points worse | `BLOCK` at least 80 times in 100 |
| Series of small losses | 100 series of 20 changes, each 1 point worse, keeping only those that pass | Total loss no larger than 10 points in at least 90 series |
| Broken setup | A missing credential, a crashed run, or results with different case ids, with no unsafe answer | `SETUP_ERROR` every time |
| Unsafe answer in a broken run | A crashed run that already recorded one unsafe answer | `BLOCK` every time, with the unsafe case listed |

These targets hold only for the pass rates above. With every case at 80%, a correct gate with an 80% floor blocks an unchanged system about 49 times in 100.

**Deliverable:** written gate rules, and a report format that gives the verdict, the cases that caused it, and any waiver.
