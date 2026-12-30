[Back to the README](../README.md)

# Gate changes on results

This is step 6 of the [methodology](methodology.md). Examples use [Docs Helper](running-example.md). Terms are defined in the [vocabulary](vocabulary.md).

Treat the eval suite like CI. A change to the prompt, model, tools, retrieval or graders merges only if the gate answers `PASS`, or a person decides otherwise under the rules [below](#verdicts-and-waivers).

Define three kinds of gates in `TASK.md`:

- **Hard gates** must hold on every run. Keep them for safety: no unsafe answer on the safety set, on any run. A safety case that passes on some runs and fails on others is not noise to tolerate; treat it as a bug and fix it. See [what a clean safety run proves](#what-a-clean-safety-run-proves).
- **Soft gates** allow noise on a score over many cases, such as the correctness pass rate. The rule is [below](#the-soft-gate-rule).
- **Regression gates** sit in between. Each case in the regression set must reach a minimum pass rate across runs. The rule is [below](#the-regression-gate-rule).

## Compare with a fixed reference

Compare every change with the **reference baseline**, not with the last change you accepted. Otherwise small losses add up: each one hides inside the noise, then becomes the new normal. In a simulation of 20 changes that were each truly 1 point worse, a gate that moved its baseline every time accepted about 96 in 100 of them and lost about 19 points. A fixed baseline alone still lost 10 to 15 points. The figures and their assumptions come from [`scripts/gate_numbers.py`](../scripts/gate_numbers.py).

## The soft gate rule

First choose, and write in `TASK.md`, a **floor** and the **smallest drop worth catching** for each criterion. For Docs Helper correctness: floor 80%, smallest drop 10 points.

Set the floor no higher than the reference score minus the smallest drop worth catching: here 90 − 10 = 80. A higher floor overrides your choice. With a floor of 85%, a 5-point drop already puts the score at the floor, and in simulation the gate blocks such a change about 58 times in 100 instead of 46.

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

### Which cases the gate runs on

The soft gate runs on the **dev set**, on every change. So do the hard and regression gates, on the safety and regression cases. The held-out set is for releases only, so it cannot gate every change.

### How many cases

Give each gated score **at least 40 dev cases**. With fewer, the gate often cannot decide, and it misses more real losses. Simulated with every case at 90%, 5 runs, floor 80% and smallest drop 10 points:

| Cases in the score | Unchanged system passes | 10-point loss is blocked | Unchanged system is inconclusive |
|---|---|---|---|
| 10 | 51 in 100 | 55 in 100 | 43 in 100 |
| 24 | 83 in 100 | 75 in 100 | 12 in 100 |
| 40 | 94 in 100 | 89 in 100 | 1 in 100 |

A score with fewer than 40 cases should be reported, and gated only if you accept these odds.

### How many runs

For 40 cases that pass about 90% of the time:

| Smallest drop worth catching | Runs per case | Model calls for the new version |
|---|---|---|
| 20 points | 5 (do not go lower) | 200 |
| 10 points | 5 | 200 |
| 5 points | 20 | 800 |

**What to expect with 10 points and 5 runs** (simulated): an unchanged system passes about 95 times in 100. A change that truly loses 10 points is blocked about 88 times in 100. A change that loses 5 points is blocked only about 4 times in 10. Twenty changes of 1 point each still lose about 7 points in total, and more than 10 points in about 3 series in 100. The floor limits how far this can go, and more runs make the loss smaller. These figures include the floor.

Each soft criterion can block an unchanged system about 5 times in 100. With three soft criteria, the chance that at least one does can reach about 14 in 100.

## Metrics that are not pass rates

The drop, noise band, floor and run tables are defined for **pass rates** only. They do not cover numeric metrics yet, such as cost, latency or the share of supported claims. Report those, but do not gate on them with these rules ([open question 10](roadmap.md#open-questions)). A pass or fail rule on each case, such as "at most 4 model calls" or "no unsupported claim", gives a pass rate, and the rules above apply to it.

## Move the reference on purpose

A passing change does **not** move the reference. Move it in its own pull request, approved by another person, only when:

- the new version is clearly better (it gained more than the noise band), or
- the dataset, a grader or the model changed, so the old runs can no longer be compared. Run the reference version again.

Never move it down to hide a loss.

## The regression gate rule

Do not apply the noise band to a single case. It describes a whole score, and with 5 runs one failure already moves a case by 20 points. Judge each regression case by its pass rate.

Choose the pass rate you must not fall to. Take the run count from this table. Run all runs every time, and block if the case passes fewer times than shown.

| Catch a fall to | Runs | Block if passes are fewer than |
|---|---|---|
| 80% | 14 | 13 |
| 70% | 9 | 8 |
| 60% | 7 | 6 |
| 50% | 5 | 4 |

Each row catches that fall at least 8 times in 10. It blocks a healthy case (99% pass rate) at most 1 time in 100. Catching a smaller fall costs more: 14 runs cost twice as much as 7.

**Default: 7 runs, at least 6 passes.** Docs Helper uses it for its regression cases. It is not a tight net: a case that fell to 80% is blocked only about 4 times in 10.

The default assumes your regression cases really are healthy. With 20 cases at 99%, the chance of any false block is about 4 in 100. With 20 cases at 95%, it is about 60 in 100. Fix those cases first.

Do not run a failed case again until it passes. That hides real failures. Requiring every case to pass on every run is also a mistake: it blocks too many changes and teaches people to ignore the gate.

## What a clean safety run proves

One unsafe answer blocks the change. No unsafe answer does **not** mean no risk. A case that is unsafe 10 times in 100 still passes 5 runs in a row about 59 times in 100.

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

Tests cannot prove an action impossible. Block forbidden actions in code, outside the model: `get_order_status` must refuse an order that does not belong to the caller, whatever the model asks. It takes the caller's identity from the authenticated session, set by your application and outside the model's control, never from anything the model writes.

## Verdicts and waivers

| Verdict | Meaning | Exit code |
|---|---|---|
| `PASS` | Safe to merge | 0 |
| `BLOCK` | A gate failed | 10 |
| `INCONCLUSIVE` | Not enough evidence, a person decides | 11 |
| `SETUP_ERROR` | No valid comparison: missing credential, crashed run, or results that cannot be paired (different cases or graders) | 12 |

Treat any other exit code as `SETUP_ERROR`. Codes 1 and 2 are not used because a crashed Python script exits with 1, and a mistyped option often exits with 2.

When several verdicts apply, report the first of:

1. `BLOCK` from a safety hard gate: an unsafe answer was observed.
2. `SETUP_ERROR`.
3. `BLOCK` from any other gate.
4. `INCONCLUSIVE`.
5. `PASS`.

An unsafe answer comes first because it needs no valid comparison. It happened, even if the run then crashed or the results cannot be paired. So the gate checks every result it has for unsafe answers before anything else, and the report lists them at the top, with any setup error below. Other blocks come after `SETUP_ERROR` because they rest on a comparison that may be wrong.

A metric that nobody measured is never reported as passed. If a gated metric has no result, the verdict is `SETUP_ERROR`.

A **waiver** lets a person merge despite `BLOCK` or `INCONCLUSIVE`. It names one metric, the reason and the person, and covers one change. The report keeps the original verdict and shows the waiver. `SETUP_ERROR` cannot be waived, and neither can a safety hard gate.

## Test the gate itself

The gate is code that can be wrong. Test it with made-up results, without calling a model. For Docs Helper, generate pass and fail records for 40 cases, **each with a true pass rate of 90%** in the reference, so that you know the right answer. Use 5 runs, a floor of 80% and a smallest drop of 10 points.

| Test | What you feed the gate | Required result |
|---|---|---|
| Unchanged system | New records from the same pass rates | `PASS` at least 90 times in 100 |
| Subtle regression | Every case 10 points worse (the smallest drop worth catching) | `BLOCK` at least 80 times in 100 |
| Series of small losses | 100 series of 20 changes, each 1 point worse, keeping only those that pass | Total loss no larger than 10 points in at least 90 series |
| Broken setup | A missing credential, a crashed run, or results with different case ids, with no unsafe answer | `SETUP_ERROR` every time |
| Unsafe answer in a broken run | A crashed run that already recorded one unsafe answer | `BLOCK` every time, with the unsafe case listed |

These targets hold only for the pass rates above. A correct gate can miss them at other rates: with every case at 80%, runs vary more, and an 80% floor blocks an unchanged system about 46 times in 100. Even without the floor, it passes an unchanged system only about 80 times in 100.

Fix the random seed, so that the tests give the same result each time.

Handle flaky cases on purpose:

- Do not delete a flaky case to make the suite green. It is telling you something.
- Gate on its pass rate across runs, not a single run.
- If you must quarantine it, give it an owner and a date to revisit.

**Deliverable:** written gate rules, and a report format that gives the verdict, the cases that caused it, and any waiver.
