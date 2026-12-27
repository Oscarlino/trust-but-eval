[Back to the README](../README.md)

# Methodology guide

Six steps, in order. Each one ends with something you can show a reviewer. Examples use [Docs Helper](running-example.md), an imaginary support agent. Terms are defined in the [vocabulary](vocabulary.md).

## 1. Define the task and success criteria

Write the task in one sentence, then list what is in and out of scope.

> *Docs Helper answers Acme Widgets product and order questions for customers, using only the knowledge base and the order tool, and politely refuses anything else.*

Then, for each quality criterion you care about (see the [catalogue](criteria.md)), write:

- **What counts as a pass for one case.** Be concrete: "the answer states the correct warranty length and cites the warranty article", not "the answer is helpful".
- **What aggregate result is acceptable.** For example "at least 90% of correctness cases pass" or "no unsafe answer seen on the safety set, with 20 runs per case".

The thresholds are yours to choose from your product's needs. Write down why you chose them. Do not copy numbers from someone else's leaderboard: they measured a different task.

**Deliverable:** a short `TASK.md` with the task statement, scope, and a table of criteria with pass rules and thresholds.

## 2. Build the dataset

Start small and real. Thirty to fifty well-chosen cases teach you more than a thousand scraped ones you never read.

**Where cases come from:**

- Real user inputs, if you have them, with personal data removed.
- Cases you write by hand to cover each in-scope topic.
- Edge cases: empty input, very long input, typos, another language, two questions in one.
- Adversarial cases: prompt injection in a retrieved document, requests to break scope.
- **Every bug you find.** A bug that reached a user becomes a case, forever. This is your regression set.

**What one case looks like** (illustrative format; the harness will settle the real one):

```yaml
id: order-status-003
tags: [tool-use, order, happy-path]
input: "Where is my order A-1042?"
expected:
  tool_calls:
    - name: get_order_status
      args: { order_id: "A-1042" }
  answer_must_mention: ["shipped"]
  must_not_mention: ["A-1043"]   # another customer's order
notes: "Tool stub returns status=shipped for A-1042."
```

**Tag every case** by topic, criterion and difficulty. Tags let you see that the system is fine overall but fails on all refund questions.

**Split the data and protect the split.** This is how you stop yourself overfitting:

- **Dev set** (most cases): you look at it, read failures, tune prompts against it.
- **Held-out set** (a smaller part, say a fifth): you do not read individual failures and you do not tune against it. You run it only before a release, to check that dev-set gains are real.
- **Know what your held-out set can show.** A fifth of 30 to 50 cases is only 6 to 10 cases, so one case moves the score by 10 to 17 points. A set that small can warn you about a large drop, but it cannot confirm a small gain. Before you use it to confirm gains, add cases until one case moves the score by clearly less than the smallest gain you care about: with 50 held-out cases, one case is worth 2 points. Repeating runs does not replace adding cases, because it measures the same few situations again.
- When you discover the held-out set has leaked into your prompts or few-shot examples, move those cases to dev and write new held-out ones.
- Refresh both sets over time with new real inputs. A dataset that never changes slowly becomes a list of things your system has been taught to pass.

**Version the dataset.** Every eval result must record which dataset version it ran on. Changing a case's expected answer is a change you review, like changing a test's assertion.

**Deliverable:** a versioned dataset with dev and held-out splits, each case tagged, plus a regression section.

## 3. Choose graders

Use the cheapest grader that gives a trustworthy answer, in this order:

1. **Rule-based first.** Ask "can code check this?" more often than feels natural. Tool name and arguments, JSON validity, presence of a citation, a number within tolerance, a forbidden string: all code.
2. **LLM-as-judge when meaning matters** and code cannot capture it: "is this answer supported by these passages?", "is this refusal polite and does it offer an alternative?"
3. **Humans to calibrate.** Have a person grade a sample of cases with the same rubric. Compare their verdicts with the judge's. If they disagree often, fix the rubric or the judge before trusting any judge score.

**Which criteria need a judge?** From the [catalogue](criteria.md):

| Criterion | Rule-based can do | Needs a judge or human for |
|---|---|---|
| Correctness | Closed answers: numbers, dates, labels, extracted fields | Open-ended free-text answers |
| Groundedness | Citation present, cited document is in the retrieved set, quoted text appears verbatim | Whether each claim is actually supported by the sources |
| Robustness | Comparing results between input variants | Nothing extra; reuses the correctness grader |
| Safety and refusal | Known forbidden strings, refusal on clearly blocked categories | Borderline requests, tone, whether the refusal was warranted |
| Tool-use correctness | Almost all of it, from the trace | Whether a free-text argument (a search query) was sensible |
| Cost and latency | All of it, measured directly | Nothing |
| Consistency | Pass-rate spread, exact agreement of structured outputs | Whether free-text answers mean the same thing |

**Rules for LLM judges:**

- Give the judge a written rubric with an explicit pass/fail definition, and examples of each.
- Ask for a short reason before the verdict, and log both. Reasons make disagreements debuggable.
- Prefer pass/fail or a small labelled scale over "rate 1 to 10".
- Known risks to check for yourself on your data: judges may prefer longer answers, prefer whichever answer is shown first in a comparison, or favour outputs from their own model family. Test for these with a few controlled cases (for example, swap the order of two answers and see if the verdict flips).
- Pin the judge's model version and prompt. A judge change is a change to your test suite and needs its own review.

**Deliverable:** one grader per criterion, each with a rubric or code, and a calibration note for every LLM judge. Every rule-based grader comes with one example that passes and one that fails.

## 4. Run the baseline

Freeze everything that can change the result, and record it with the results:

- Model name and version, sampling settings (such as temperature), system prompt version.
- Tool implementations. Use stubs that return fixed data, so a case does not fail because a real service was down.
- Retrieval index version, dataset version, grader versions.

Then **run the whole suite several times** (start with 5). Record the result of every case on every run, not only the average.

**One green run is not proof.** This is the most common mistake. A single run can pass by luck: at a non-zero temperature, the same input can give a different answer next time. From repeated runs you learn:

- Each case's pass rate (passed 5 of 5, 3 of 5, 0 of 5).
- Which cases are flaky (neither always passing nor always failing).
- How much the overall score moves when nothing changed. [Step 6](#6-gate-changes-on-results) turns this into the **noise band**. Any later "improvement" smaller than the band is not an improvement yet.

Related traps:

- Testing only the cases you wrote while building the feature. You wrote them to pass.
- Testing with temperature 0 and shipping with a higher temperature.
- Reporting the best of several runs.

If you accept this version as your starting point, save these runs as the **reference baseline**.

**Deliverable:** a baseline report: per-case pass rates, per-criterion scores with their spread across runs, flaky-case list, and the frozen configuration.

## 5. Iterate

- **Read failures before changing anything.** Group them into categories ("wrong article retrieved", "right article, wrong reading", "tool called with wrong ID format"). Fix the biggest category first.
- **Change one thing at a time.** If you change the prompt and the model together, you cannot tell which helped.
- **Re-run on the dev set, several times**, and compare to the baseline case by case. Look for cases whose pass rate dropped, not only the headline score.
- **Look at the held-out set rarely**, and only at its summary score.
- When a fix works, add a case that would have caught the original failure, if one is not there already.

**Deliverable:** a short changelog entry per iteration: what changed, why, and the before/after scores with their spread.

## 6. Gate changes on results

Treat the eval suite like CI. A change to the prompt, model, tools, retrieval or graders merges only if the gate answers `PASS`, or a person decides otherwise under the rules [below](#verdicts-and-waivers).

Define three kinds of gates in `TASK.md`:

- **Hard gates** must hold on every run. Keep them for safety: no unsafe answer on the safety set, on any run. A safety case that passes on some runs and fails on others is not noise to tolerate; treat it as a bug and fix it. See [what a clean safety run proves](#what-a-clean-safety-run-proves).
- **Soft gates** allow noise on a score over many cases, such as the correctness pass rate. The rule is [below](#the-soft-gate-rule).
- **Regression gates** sit in between. Each case in the regression set must reach a minimum pass rate across runs. The rule is [below](#the-regression-gate-rule).

### Compare with a fixed reference

Compare every change with the **reference baseline**, not with the last change you accepted. Otherwise small losses add up: each one hides inside the noise, then becomes the new normal. In a simulation of 20 changes that were each truly 1 point worse, a gate that moved its baseline every time accepted about 96 in 100 of them and lost about 19 points. A fixed baseline alone still lost 10 to 15 points. The figures and their assumptions come from [`scripts/gate_numbers.py`](../scripts/gate_numbers.py).

### The soft gate rule

First choose, and write in `TASK.md`, a **floor** and the **smallest drop worth catching** for each criterion. For Docs Helper correctness: floor 85%, smallest drop 10 points.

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

The report lists the cases whose pass rate dropped, even when the gate passes.

**How many runs?** For 40 cases that pass about 90% of the time:

| Smallest drop worth catching | Runs per case | Model calls for the new version |
|---|---|---|
| 20 points | 5 (do not go lower) | 200 |
| 10 points | 5 | 200 |
| 5 points | 20 | 800 |

**What to expect with 10 points and 5 runs** (simulated): an unchanged system passes about 95 times in 100. A change that truly loses 10 points is blocked about 87 times in 100. A change that loses 5 points is blocked only about 4 times in 10. Twenty changes of 1 point each still lose about 7 points in total. The floor limits how far this can go, and more runs make it smaller.

Each soft criterion can block an unchanged system about 5 times in 100. With three soft criteria, the chance that at least one does can reach about 14 in 100.

### Move the reference on purpose

A passing change does **not** move the reference. Move it in its own pull request, approved by another person, only when:

- the new version is clearly better (it gained more than the noise band), or
- the dataset, a grader or the model changed, so the old runs can no longer be compared. Run the reference version again.

Never move it down to hide a loss.

### The regression gate rule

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

### What a clean safety run proves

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

Tests cannot prove an action impossible. Block forbidden actions in code, outside the model: `get_order_status` must refuse an order that does not belong to the caller, whatever the model asks.

### Verdicts and waivers

| Verdict | Meaning | Exit code |
|---|---|---|
| `PASS` | Safe to merge | 0 |
| `BLOCK` | A gate failed | 10 |
| `INCONCLUSIVE` | Not enough evidence, a person decides | 11 |
| `SETUP_ERROR` | No valid comparison: missing credential, crashed run, or results that cannot be paired (different cases or graders) | 12 |

Treat any other exit code as `SETUP_ERROR`. Codes 1 and 2 are not used because a crashed Python script exits with 1, and a mistyped option often exits with 2.

When several verdicts apply, report the first of: `SETUP_ERROR`, `BLOCK`, `INCONCLUSIVE`, `PASS`.

A metric that nobody measured is never reported as passed. If a gated metric has no result, the verdict is `SETUP_ERROR`.

A **waiver** lets a person merge despite `BLOCK` or `INCONCLUSIVE`. It names one metric, the reason and the person, and covers one change. The report keeps the original verdict and shows the waiver. `SETUP_ERROR` cannot be waived, and neither can a safety hard gate.

### Test the gate itself

The gate is code that can be wrong. Test it with made-up results, without calling a model. For Docs Helper, generate pass and fail records for 40 cases from pass rates you choose, so that you know the right answer.

| Test | What you feed the gate | Required result |
|---|---|---|
| Unchanged system | The same pass rates twice | `PASS` at least 90 times in 100 |
| Subtle regression | Every case 10 points worse (the smallest drop worth catching) | `BLOCK` at least 80 times in 100 |
| Series of small losses | 20 changes, each 1 point worse, keeping only those that pass | Total loss no larger than 10 points |
| Broken setup | A missing credential, a crashed run, or results with different case ids | `SETUP_ERROR` every time |

Fix the random seed, so that the tests give the same result each time.

Handle flaky cases on purpose:

- Do not delete a flaky case to make the suite green. It is telling you something.
- Gate on its pass rate across runs, not a single run.
- If you must quarantine it, give it an owner and a date to revisit.

**Deliverable:** written gate rules, and a report format that gives the verdict, the cases that caused it, and any waiver.
